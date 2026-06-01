import uuid
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload
from app.models.loan import Loan
from app.models.transaction import Transaction, TransactionType
from app.repositories.base_repository import BaseRepository
from app.schemas.loan import LoanRead, LoanDetailRead, LoanTransactionRead


def _load_options():
    return (
        joinedload(Loan.account),
        selectinload(Loan.transactions),
    )


def _compute_balance(transactions: list[Transaction]) -> Decimal:
    return sum(
        (t.amount if t.type == TransactionType.expense else -t.amount)
        for t in transactions
    ) or Decimal("0.00")


def _to_loan_read(loan: Loan) -> LoanRead:
    return LoanRead(
        id=loan.id,
        borrower_name=loan.borrower_name,
        account_id=loan.account_id,
        account_name=loan.account.name,
        note=loan.note,
        outstanding_balance=_compute_balance(loan.transactions),
        transaction_count=len(loan.transactions),
        created_at=loan.created_at,
        updated_at=loan.updated_at,
    )


def _to_loan_detail_read(loan: Loan) -> LoanDetailRead:
    return LoanDetailRead(
        id=loan.id,
        borrower_name=loan.borrower_name,
        account_id=loan.account_id,
        account_name=loan.account.name,
        note=loan.note,
        outstanding_balance=_compute_balance(loan.transactions),
        transaction_count=len(loan.transactions),
        created_at=loan.created_at,
        updated_at=loan.updated_at,
        transactions=[
            LoanTransactionRead(
                id=t.id,
                account_id=t.account_id,
                type=t.type,
                amount=t.amount,
                date=t.date,
                note=t.note,
                loan_id=t.loan_id,
                created_at=t.created_at,
                updated_at=t.updated_at,
            )
            for t in sorted(loan.transactions, key=lambda t: t.date)
        ],
    )


class LoanRepository(BaseRepository[Loan]):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, loan_id: uuid.UUID) -> Loan | None:
        result = await self._session.execute(
            select(Loan).options(*_load_options()).where(Loan.id == loan_id)
        )
        return result.unique().scalar_one_or_none()

    async def get_all(self) -> list[Loan]:
        result = await self._session.execute(
            select(Loan).options(*_load_options()).order_by(Loan.created_at.desc())
        )
        return list(result.unique().scalars().all())

    async def create(self, data: dict) -> Loan:
        loan = Loan(**data)
        self._session.add(loan)
        await self._session.flush()
        return loan

    async def delete_by_id(self, loan_id: uuid.UUID) -> None:
        loan = await self._session.get(Loan, loan_id)
        if loan is not None:
            await self._session.delete(loan)
            await self._session.commit()

    def to_read(self, loan: Loan) -> LoanRead:
        return _to_loan_read(loan)

    def to_detail_read(self, loan: Loan) -> LoanDetailRead:
        return _to_loan_detail_read(loan)
