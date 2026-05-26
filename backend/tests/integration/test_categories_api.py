import pytest


@pytest.mark.integration
class TestCategoriesAPI:
    async def test_list_categories_returns_12_roots(self, async_test_client):
        response = await async_test_client.get("/api/v1/categories")
        assert response.status_code == 200
        categories = response.json()
        assert len(categories) == 12

    async def test_each_root_has_non_null_color(self, async_test_client):
        response = await async_test_client.get("/api/v1/categories")
        for cat in response.json():
            assert cat["color"] is not None, f"Root category '{cat['name']}' has null color"

    async def test_each_root_has_children_list(self, async_test_client):
        response = await async_test_client.get("/api/v1/categories")
        for cat in response.json():
            assert isinstance(cat["children"], list), f"Category '{cat['name']}' missing children"

    async def test_most_roots_have_sub_categories(self, async_test_client):
        response = await async_test_client.get("/api/v1/categories")
        categories_with_children = [c for c in response.json() if len(c["children"]) > 0]
        assert len(categories_with_children) >= 10, "Expected most categories to have sub-categories"

    async def test_sub_categories_inherit_parent_color(self, async_test_client):
        response = await async_test_client.get("/api/v1/categories")
        for root in response.json():
            for child in root["children"]:
                assert child["color"] == root["color"], (
                    f"Sub-category '{child['name']}' color '{child['color']}' != parent '{root['color']}'"
                )
