import pytest
from unittest.mock import AsyncMock, MagicMock
from app.repositories.account_repository import AccountRepository
from app.repositories.category_repository import CategoryRepository
from app.repositories.transaction_repository import TransactionRepository


@pytest.fixture
def mock_account_repo() -> MagicMock:
    repo = MagicMock(spec=AccountRepository)
    repo.get_all_with_balance = AsyncMock(return_value=[])
    repo.get_with_balance = AsyncMock(return_value=None)
    repo.get_by_id = AsyncMock(return_value=None)
    repo.create = AsyncMock()
    repo.update = AsyncMock()
    return repo


@pytest.fixture
def mock_transaction_repo() -> MagicMock:
    repo = MagicMock(spec=TransactionRepository)
    repo.get_by_id = AsyncMock(return_value=None)
    repo.get_by_account = AsyncMock(return_value=(0, []))
    repo.create = AsyncMock()
    repo.update = AsyncMock()
    repo.delete_by_id = AsyncMock()
    repo.create_transfer_pair = AsyncMock()
    repo.update_transfer_pair = AsyncMock()
    repo.delete_transfer_pair = AsyncMock()
    return repo


@pytest.fixture
def mock_category_repo() -> MagicMock:
    repo = MagicMock(spec=CategoryRepository)
    repo.get_by_id = AsyncMock(return_value=None)
    repo.get_all_as_tree = AsyncMock(return_value=[])
    return repo
