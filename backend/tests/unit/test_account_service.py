import uuid
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock
import pytest
from fastapi import HTTPException

from app.schemas.account import AccountCreate, AccountRead
from app.services.account_service import AccountService


def _make_account_read(
    id: uuid.UUID | None = None,
    name: str = "Test",
    initial_balance: Decimal = Decimal("0.00"),
    current_balance: Decimal = Decimal("0.00"),
) -> AccountRead:
    from datetime import datetime, timezone
    return AccountRead(
        id=id or uuid.uuid4(),
        name=name,
        initial_balance=initial_balance,
        current_balance=current_balance,
        created_at=datetime.now(timezone.utc),
    )


@pytest.mark.unit
class TestAccountServiceListAccounts:
    async def test_list_accounts_returns_all_with_balance(self, mock_account_repo):
        accounts = [_make_account_read(name="Savings", current_balance=Decimal("500.00"))]
        mock_account_repo.get_all_with_balance = AsyncMock(return_value=accounts)
        service = AccountService(mock_account_repo)

        result = await service.list_accounts()

        assert result == accounts
        mock_account_repo.get_all_with_balance.assert_called_once()

    async def test_list_accounts_returns_empty_list(self, mock_account_repo):
        mock_account_repo.get_all_with_balance = AsyncMock(return_value=[])
        service = AccountService(mock_account_repo)

        result = await service.list_accounts()

        assert result == []


@pytest.mark.unit
class TestAccountServiceCreateAccount:
    async def test_create_account_returns_created_with_initial_balance(self, mock_account_repo):
        account_id = uuid.uuid4()
        created = MagicMock(id=account_id)
        expected = _make_account_read(id=account_id, name="Checking", initial_balance=Decimal("1000.00"), current_balance=Decimal("1000.00"))
        mock_account_repo.create = AsyncMock(return_value=created)
        mock_account_repo.get_with_balance = AsyncMock(return_value=expected)
        service = AccountService(mock_account_repo)

        result = await service.create_account(AccountCreate(name="Checking", initial_balance=Decimal("1000.00")))

        assert result.name == "Checking"
        assert result.current_balance == Decimal("1000.00")

    async def test_create_account_zero_balance_default(self, mock_account_repo):
        account_id = uuid.uuid4()
        created = MagicMock(id=account_id)
        expected = _make_account_read(id=account_id, name="New Account")
        mock_account_repo.create = AsyncMock(return_value=created)
        mock_account_repo.get_with_balance = AsyncMock(return_value=expected)
        service = AccountService(mock_account_repo)

        result = await service.create_account(AccountCreate(name="New Account"))

        assert result.current_balance == Decimal("0.00")


@pytest.mark.unit
class TestAccountServiceGetAccount:
    async def test_get_account_raises_404_when_not_found(self, mock_account_repo):
        mock_account_repo.get_with_balance = AsyncMock(return_value=None)
        service = AccountService(mock_account_repo)

        with pytest.raises(HTTPException) as exc_info:
            await service.get_account(uuid.uuid4())

        assert exc_info.value.status_code == 404
        assert "not found" in exc_info.value.detail.lower()

    async def test_get_account_returns_account_when_found(self, mock_account_repo):
        account_id = uuid.uuid4()
        expected = _make_account_read(id=account_id, name="Found Account")
        mock_account_repo.get_with_balance = AsyncMock(return_value=expected)
        service = AccountService(mock_account_repo)

        result = await service.get_account(account_id)

        assert result.id == account_id
