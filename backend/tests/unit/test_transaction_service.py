import uuid
from datetime import date
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock
import pytest
from fastapi import HTTPException

from app.models.transaction import TransactionType
from app.schemas.transaction import TransactionCreate, TransactionUpdate
from app.services.transaction_service import TransactionService


def _make_transaction_mock(
    id: uuid.UUID | None = None,
    account_id: uuid.UUID | None = None,
    type: TransactionType = TransactionType.expense,
    amount: Decimal = Decimal("50.00"),
):
    from app.schemas.category import CategoryRead
    cat = CategoryRead(id=uuid.uuid4(), name="Groceries", color="#FF5722", parent_id=None, sort_order=1, children=[])
    t = MagicMock()
    t.id = id or uuid.uuid4()
    t.account_id = account_id or uuid.uuid4()
    t.type = type.value
    t.amount = amount
    t.date = date.today()
    t.note = None
    t.category = MagicMock(
        id=cat.id, name=cat.name, color=cat.color, parent_id=cat.parent_id, sort_order=cat.sort_order, children=[]
    )
    t.created_at = MagicMock()
    t.updated_at = MagicMock()
    return t


@pytest.mark.unit
class TestTransactionServiceCreate:
    async def test_create_transaction_raises_404_for_unknown_account(
        self, mock_account_repo, mock_transaction_repo, mock_category_repo
    ):
        mock_account_repo.get_by_id = AsyncMock(return_value=None)
        service = TransactionService(mock_transaction_repo, mock_account_repo, mock_category_repo)
        data = TransactionCreate(type="expense", amount=Decimal("10.00"), date=date.today(), category_id=uuid.uuid4())

        with pytest.raises(HTTPException) as exc_info:
            await service.create_transaction(uuid.uuid4(), data)

        assert exc_info.value.status_code == 404

    async def test_create_transaction_raises_404_for_unknown_category(
        self, mock_account_repo, mock_transaction_repo, mock_category_repo
    ):
        mock_account_repo.get_by_id = AsyncMock(return_value=MagicMock())
        mock_category_repo.get_by_id = AsyncMock(return_value=None)
        service = TransactionService(mock_transaction_repo, mock_account_repo, mock_category_repo)
        data = TransactionCreate(type="expense", amount=Decimal("10.00"), date=date.today(), category_id=uuid.uuid4())

        with pytest.raises(HTTPException) as exc_info:
            await service.create_transaction(uuid.uuid4(), data)

        assert exc_info.value.status_code == 404

    async def test_create_transaction_succeeds(
        self, mock_account_repo, mock_transaction_repo, mock_category_repo
    ):
        account_id = uuid.uuid4()
        category_id = uuid.uuid4()
        mock_account_repo.get_by_id = AsyncMock(return_value=MagicMock())
        mock_category_repo.get_by_id = AsyncMock(return_value=MagicMock())
        txn = _make_transaction_mock(account_id=account_id)
        mock_transaction_repo.create = AsyncMock(return_value=txn)
        service = TransactionService(mock_transaction_repo, mock_account_repo, mock_category_repo)
        data = TransactionCreate(
            type="expense", amount=Decimal("25.00"), date=date.today(), category_id=category_id
        )

        result = await service.create_transaction(account_id, data)

        assert result.amount == Decimal("50.00")


@pytest.mark.unit
class TestTransactionServiceUpdate:
    async def test_update_raises_404_for_unknown_account(
        self, mock_account_repo, mock_transaction_repo, mock_category_repo
    ):
        mock_account_repo.get_by_id = AsyncMock(return_value=None)
        service = TransactionService(mock_transaction_repo, mock_account_repo, mock_category_repo)

        with pytest.raises(HTTPException) as exc_info:
            await service.update_transaction(uuid.uuid4(), uuid.uuid4(), TransactionUpdate())

        assert exc_info.value.status_code == 404

    async def test_update_raises_404_for_unknown_transaction(
        self, mock_account_repo, mock_transaction_repo, mock_category_repo
    ):
        mock_account_repo.get_by_id = AsyncMock(return_value=MagicMock())
        mock_transaction_repo.get_by_id = AsyncMock(return_value=None)
        service = TransactionService(mock_transaction_repo, mock_account_repo, mock_category_repo)

        with pytest.raises(HTTPException) as exc_info:
            await service.update_transaction(uuid.uuid4(), uuid.uuid4(), TransactionUpdate())

        assert exc_info.value.status_code == 404

    async def test_update_partial_preserves_unchanged_fields(
        self, mock_account_repo, mock_transaction_repo, mock_category_repo
    ):
        account_id = uuid.uuid4()
        txn_id = uuid.uuid4()
        original = _make_transaction_mock(id=txn_id, account_id=account_id)
        updated = _make_transaction_mock(id=txn_id, account_id=account_id, amount=Decimal("99.00"))
        mock_account_repo.get_by_id = AsyncMock(return_value=MagicMock())
        mock_transaction_repo.get_by_id = AsyncMock(return_value=original)
        mock_transaction_repo.update = AsyncMock(return_value=updated)
        service = TransactionService(mock_transaction_repo, mock_account_repo, mock_category_repo)

        result = await service.update_transaction(account_id, txn_id, TransactionUpdate(amount=Decimal("99.00")))

        assert result.amount == Decimal("99.00")
