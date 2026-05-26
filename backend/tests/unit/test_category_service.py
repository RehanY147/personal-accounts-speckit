import pytest
from unittest.mock import AsyncMock

from app.schemas.category import CategoryRead
from app.services.category_service import CategoryService
import uuid


@pytest.mark.unit
class TestCategoryService:
    async def test_get_category_tree_returns_tree(self, mock_category_repo):
        categories = [
            CategoryRead(id=uuid.uuid4(), name="Housing", color="#1E88E5", parent_id=None, sort_order=1, children=[])
        ]
        mock_category_repo.get_all_as_tree = AsyncMock(return_value=categories)
        service = CategoryService(mock_category_repo)

        result = await service.get_category_tree()

        assert len(result) == 1
        assert result[0].name == "Housing"

    async def test_get_category_tree_empty(self, mock_category_repo):
        mock_category_repo.get_all_as_tree = AsyncMock(return_value=[])
        service = CategoryService(mock_category_repo)

        result = await service.get_category_tree()

        assert result == []
