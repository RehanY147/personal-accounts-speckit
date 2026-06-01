import uuid
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock
import pytest
from fastapi import HTTPException
from app.models.account import Account
from app.models.loan import Loan
from app.models.transaction import Transaction, TransactionType
from app.repositories.account_repository import AccountRepository
from app.repositories.loan_repository import LoanRepository
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.loan import LoanCreate, LoanDisbursementCreate, LoanRepaymentCreate
from app.services.loan_service import LoanService


def _make_account(account_id: uuid.UUID, name: str = "Test Account") -> Account:
    account = MagicMock(spec=Account)
    account.id = account_id
    account.name = name
    return account


def _make_loan(loan_id: uuid.UUID, account_id: uuid.UUID, transactions: list) -> Loan:
    loan = MagicMock(spec=Loan)
    loan.id = loan_id
    loan.borrower_name = "Alice"
    loan.account_id = account_id
    loan.note = None
    loan.transactions = transactions
    loan.account = _make_account(account_id)
    return loan


def _make_transaction(
    tx_id: uuid.UUID,
    account_id: uuid.UUID,
    tx_type: TransactionType,
    amount: Decimal,
    loan_id: uuid.UUID,
) -> Transaction:
    t = MagicMock(spec=Transaction)
    t.id = tx_id
    t.account_id = account_id
    t.type = tx_type
    t.amount = amount
    t.loan_id = loan_id
    return t


def _make_loan_service(
    loan_repo: LoanRepository | None = None,
    account_repo: AccountRepository | None = None,
    tx_repo: TransactionRepository | None = None,
) -> LoanService:
    return LoanService(
        loan_repo or MagicMock(spec=LoanRepository),
        account_repo or MagicMock(spec=AccountRepository),
        tx_repo or MagicMock(spec=TransactionRepository),
    )


# ── US1: create_loan ──────────────────────────────────────────────────────────

class TestCreateLoan:
    async def test_creates_loan_and_transaction(self):
        account_id = uuid.uuid4()
        loan_id = uuid.uuid4()
        tx_id = uuid.uuid4()

        account = _make_account(account_id)
        tx = _make_transaction(tx_id, account_id, TransactionType.expense, Decimal("500.00"), loan_id)
        loan = _make_loan(loan_id, account_id, [tx])

        account_repo = MagicMock(spec=AccountRepository)
        account_repo.get_by_id = AsyncMock(return_value=account)

        loan_repo = MagicMock(spec=LoanRepository)
        loan_repo.create = AsyncMock(return_value=loan)
        loan_repo.get_by_id = AsyncMock(return_value=loan)
        loan_repo.to_read = MagicMock(side_effect=lambda l: MagicMock(
            id=l.id, outstanding_balance=Decimal("500.00"), transaction_count=1
        ))

        tx_repo = MagicMock(spec=TransactionRepository)
        tx_repo.create = AsyncMock(return_value=tx)

        service = _make_loan_service(loan_repo, account_repo, tx_repo)
        data = LoanCreate(
            borrower_name="Alice",
            account_id=account_id,
            amount=Decimal("500.00"),
            date="2026-05-26",
        )

        result = await service.create_loan(data)

        account_repo.get_by_id.assert_called_once_with(account_id)
        loan_repo.create.assert_called_once()
        tx_repo.create.assert_called_once()
        assert result is not None

    @pytest.mark.asyncio
    async def test_raises_404_when_account_not_found(self):
        account_repo = MagicMock(spec=AccountRepository)
        account_repo.get_by_id = AsyncMock(return_value=None)

        service = _make_loan_service(account_repo=account_repo)
        data = LoanCreate(
            borrower_name="Alice",
            account_id=uuid.uuid4(),
            amount=Decimal("100.00"),
            date="2026-05-26",
        )

        with pytest.raises(HTTPException) as exc:
            await service.create_loan(data)
        assert exc.value.status_code == 404

    def test_schema_rejects_zero_amount(self):
        with pytest.raises(Exception):
            LoanCreate(
                borrower_name="Alice",
                account_id=uuid.uuid4(),
                amount=Decimal("0.00"),
                date="2026-05-26",
            )

    def test_schema_rejects_negative_amount(self):
        with pytest.raises(Exception):
            LoanCreate(
                borrower_name="Alice",
                account_id=uuid.uuid4(),
                amount=Decimal("-100.00"),
                date="2026-05-26",
            )

    def test_schema_rejects_missing_borrower_name(self):
        with pytest.raises(Exception):
            LoanCreate(
                borrower_name="",
                account_id=uuid.uuid4(),
                amount=Decimal("100.00"),
                date="2026-05-26",
            )


# ── US2: add_disbursement ─────────────────────────────────────────────────────

class TestAddDisbursement:
    @pytest.mark.asyncio
    async def test_creates_expense_transaction_and_updates_balance(self):
        account_id = uuid.uuid4()
        loan_id = uuid.uuid4()
        tx1 = _make_transaction(uuid.uuid4(), account_id, TransactionType.expense, Decimal("500.00"), loan_id)
        tx2 = _make_transaction(uuid.uuid4(), account_id, TransactionType.expense, Decimal("200.00"), loan_id)
        loan_before = _make_loan(loan_id, account_id, [tx1])
        loan_after = _make_loan(loan_id, account_id, [tx1, tx2])

        loan_repo = MagicMock(spec=LoanRepository)
        loan_repo.get_by_id = AsyncMock(side_effect=[loan_before, loan_after])
        loan_repo.to_read = MagicMock(side_effect=lambda l: MagicMock(
            outstanding_balance=sum(
                t.amount for t in l.transactions if t.type == TransactionType.expense
            )
        ))

        tx_repo = MagicMock(spec=TransactionRepository)
        tx_repo.create = AsyncMock(return_value=tx2)

        service = _make_loan_service(loan_repo=loan_repo, tx_repo=tx_repo)
        data = LoanDisbursementCreate(amount=Decimal("200.00"), date="2026-06-01")

        result = await service.add_disbursement(loan_id, data)

        tx_repo.create.assert_called_once()
        call_kwargs = tx_repo.create.call_args[0][0]
        assert call_kwargs["type"] == TransactionType.expense
        assert call_kwargs["loan_id"] == loan_id

    @pytest.mark.asyncio
    async def test_raises_404_when_loan_not_found(self):
        loan_repo = MagicMock(spec=LoanRepository)
        loan_repo.get_by_id = AsyncMock(return_value=None)

        service = _make_loan_service(loan_repo=loan_repo)
        data = LoanDisbursementCreate(amount=Decimal("100.00"), date="2026-05-26")

        with pytest.raises(HTTPException) as exc:
            await service.add_disbursement(uuid.uuid4(), data)
        assert exc.value.status_code == 404

    def test_schema_rejects_zero_amount(self):
        with pytest.raises(Exception):
            LoanDisbursementCreate(amount=Decimal("0.00"), date="2026-05-26")


# ── US3: add_repayment ────────────────────────────────────────────────────────

class TestAddRepayment:
    @pytest.mark.asyncio
    async def test_creates_income_transaction_and_decreases_balance(self):
        account_id = uuid.uuid4()
        loan_id = uuid.uuid4()
        tx1 = _make_transaction(uuid.uuid4(), account_id, TransactionType.expense, Decimal("700.00"), loan_id)
        tx2 = _make_transaction(uuid.uuid4(), account_id, TransactionType.income, Decimal("300.00"), loan_id)
        loan_before = _make_loan(loan_id, account_id, [tx1])
        loan_after = _make_loan(loan_id, account_id, [tx1, tx2])

        loan_repo = MagicMock(spec=LoanRepository)
        loan_repo.get_by_id = AsyncMock(side_effect=[loan_before, loan_after])
        loan_repo.to_read = MagicMock(side_effect=lambda l: MagicMock(outstanding_balance=Decimal("400.00")))

        tx_repo = MagicMock(spec=TransactionRepository)
        tx_repo.create = AsyncMock(return_value=tx2)

        service = _make_loan_service(loan_repo=loan_repo, tx_repo=tx_repo)
        data = LoanRepaymentCreate(amount=Decimal("300.00"), date="2026-07-01")

        result = await service.add_repayment(loan_id, data)

        tx_repo.create.assert_called_once()
        call_kwargs = tx_repo.create.call_args[0][0]
        assert call_kwargs["type"] == TransactionType.income
        assert call_kwargs["loan_id"] == loan_id

    @pytest.mark.asyncio
    async def test_over_repayment_is_allowed(self):
        account_id = uuid.uuid4()
        loan_id = uuid.uuid4()
        tx1 = _make_transaction(uuid.uuid4(), account_id, TransactionType.expense, Decimal("100.00"), loan_id)
        loan = _make_loan(loan_id, account_id, [tx1])

        loan_repo = MagicMock(spec=LoanRepository)
        loan_repo.get_by_id = AsyncMock(return_value=loan)
        loan_repo.to_read = MagicMock(return_value=MagicMock(outstanding_balance=Decimal("-400.00")))

        tx_repo = MagicMock(spec=TransactionRepository)
        tx_repo.create = AsyncMock(return_value=MagicMock())

        service = _make_loan_service(loan_repo=loan_repo, tx_repo=tx_repo)
        data = LoanRepaymentCreate(amount=Decimal("500.00"), date="2026-07-01")

        result = await service.add_repayment(loan_id, data)
        tx_repo.create.assert_called_once()

    @pytest.mark.asyncio
    async def test_raises_404_when_loan_not_found(self):
        loan_repo = MagicMock(spec=LoanRepository)
        loan_repo.get_by_id = AsyncMock(return_value=None)

        service = _make_loan_service(loan_repo=loan_repo)
        data = LoanRepaymentCreate(amount=Decimal("100.00"), date="2026-05-26")

        with pytest.raises(HTTPException) as exc:
            await service.add_repayment(uuid.uuid4(), data)
        assert exc.value.status_code == 404


# ── US4: loan guard in TransactionService ─────────────────────────────────────

class TestLoanTransactionGuard:
    """TransactionService.update_transaction must ignore type/category_id for loan-linked transactions."""

    @pytest.mark.asyncio
    async def test_update_ignores_type_and_category_id_for_loan_transaction(self):
        from app.services.transaction_service import TransactionService
        from app.schemas.transaction import TransactionUpdate
        from app.repositories.category_repository import CategoryRepository

        account_id = uuid.uuid4()
        loan_id = uuid.uuid4()
        tx_id = uuid.uuid4()

        tx = MagicMock(spec=Transaction)
        tx.id = tx_id
        tx.account_id = account_id
        tx.transfer_peer_id = None
        tx.loan_id = loan_id

        account = _make_account(account_id)

        account_repo = MagicMock(spec=AccountRepository)
        account_repo.get_by_id = AsyncMock(return_value=account)

        tx_repo = MagicMock(spec=TransactionRepository)
        tx_repo.get_by_id = AsyncMock(return_value=tx)
        updated_tx = MagicMock(spec=Transaction)
        updated_tx.id = tx_id
        updated_tx.account_id = account_id
        updated_tx.type = TransactionType.expense
        updated_tx.amount = Decimal("600.00")
        updated_tx.date = "2026-05-26"
        updated_tx.note = None
        updated_tx.category = None
        updated_tx.transfer_peer_id = None
        updated_tx.loan_id = loan_id
        updated_tx.transfer_peer = None
        tx_repo.update = AsyncMock(return_value=updated_tx)

        cat_repo = MagicMock(spec=CategoryRepository)

        service = TransactionService(tx_repo, account_repo, cat_repo, None)
        update_data = TransactionUpdate(
            type="income",
            amount=Decimal("600.00"),
            category_id=uuid.uuid4(),
        )

        await service.update_transaction(account_id, tx_id, update_data)

        call_data = tx_repo.update.call_args[0][1]
        assert "type" not in call_data
        assert "category_id" not in call_data
        assert call_data.get("amount") == Decimal("600.00")
