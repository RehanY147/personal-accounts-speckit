import pytest


@pytest.mark.integration
class TestAccountsAPI:
    async def test_list_accounts_returns_empty_list(self, async_test_client):
        response = await async_test_client.get("/api/v1/accounts")
        assert response.status_code == 200
        assert response.json() == []

    async def test_create_account_returns_201_with_balance(self, async_test_client):
        payload = {"name": "Integration Test Account", "initial_balance": 500.00}
        response = await async_test_client.post("/api/v1/accounts", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Integration Test Account"
        assert float(data["initial_balance"]) == 500.0
        assert float(data["current_balance"]) == 500.0
        assert "id" in data

    async def test_get_account_returns_404_for_unknown_id(self, async_test_client):
        response = await async_test_client.get("/api/v1/accounts/00000000-0000-0000-0000-000000000000")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    async def test_get_account_after_create(self, async_test_client):
        create_response = await async_test_client.post(
            "/api/v1/accounts", json={"name": "Get Test Account", "initial_balance": 0}
        )
        account_id = create_response.json()["id"]

        get_response = await async_test_client.get(f"/api/v1/accounts/{account_id}")
        assert get_response.status_code == 200
        assert get_response.json()["id"] == account_id
