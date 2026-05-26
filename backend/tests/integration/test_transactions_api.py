import pytest


@pytest.mark.integration
class TestTransactionsAPI:
    async def _create_account(self, client, name: str = "Test Account") -> str:
        resp = await client.post("/api/v1/accounts", json={"name": name, "initial_balance": 1000.0})
        return resp.json()["id"]

    async def _get_first_category(self, client) -> str:
        resp = await client.get("/api/v1/categories")
        categories = resp.json()
        for cat in categories:
            if cat["children"]:
                return cat["children"][0]["id"]
        return categories[0]["id"]

    async def test_list_transactions_returns_empty_for_new_account(self, async_test_client):
        account_id = await self._create_account(async_test_client, "Empty Account")
        response = await async_test_client.get(f"/api/v1/accounts/{account_id}/transactions")
        assert response.status_code == 200
        assert response.json()["total"] == 0
        assert response.json()["items"] == []

    async def test_create_transaction_returns_201(self, async_test_client):
        account_id = await self._create_account(async_test_client, "Txn Account")
        category_id = await self._get_first_category(async_test_client)
        payload = {
            "type": "expense",
            "amount": 45.50,
            "date": "2026-05-26",
            "category_id": category_id,
            "note": "Test transaction",
        }
        response = await async_test_client.post(f"/api/v1/accounts/{account_id}/transactions", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert float(data["amount"]) == 45.50
        assert data["type"] == "expense"
        assert "category" in data
        assert data["category"]["id"] == category_id

    async def test_create_transaction_with_zero_amount_returns_422(self, async_test_client):
        account_id = await self._create_account(async_test_client, "Zero Amount Account")
        category_id = await self._get_first_category(async_test_client)
        payload = {"type": "expense", "amount": 0, "date": "2026-05-26", "category_id": category_id}
        response = await async_test_client.post(f"/api/v1/accounts/{account_id}/transactions", json=payload)
        assert response.status_code == 422

    async def test_create_transaction_for_unknown_account_returns_404(self, async_test_client):
        category_id = await self._get_first_category(async_test_client)
        payload = {"type": "income", "amount": 100.0, "date": "2026-05-26", "category_id": category_id}
        response = await async_test_client.post(
            "/api/v1/accounts/00000000-0000-0000-0000-000000000000/transactions", json=payload
        )
        assert response.status_code == 404

    async def test_patch_transaction_updates_amount(self, async_test_client):
        account_id = await self._create_account(async_test_client, "Patch Account")
        category_id = await self._get_first_category(async_test_client)
        create_resp = await async_test_client.post(
            f"/api/v1/accounts/{account_id}/transactions",
            json={"type": "expense", "amount": 50.0, "date": "2026-05-26", "category_id": category_id},
        )
        txn_id = create_resp.json()["id"]

        patch_resp = await async_test_client.patch(
            f"/api/v1/accounts/{account_id}/transactions/{txn_id}",
            json={"amount": 75.0},
        )
        assert patch_resp.status_code == 200
        assert float(patch_resp.json()["amount"]) == 75.0

    async def test_patch_unknown_transaction_returns_404(self, async_test_client):
        account_id = await self._create_account(async_test_client, "404 Patch Account")
        response = await async_test_client.patch(
            f"/api/v1/accounts/{account_id}/transactions/00000000-0000-0000-0000-000000000000",
            json={"amount": 10.0},
        )
        assert response.status_code == 404

    async def test_patch_with_negative_amount_returns_422(self, async_test_client):
        account_id = await self._create_account(async_test_client, "Neg Patch Account")
        category_id = await self._get_first_category(async_test_client)
        create_resp = await async_test_client.post(
            f"/api/v1/accounts/{account_id}/transactions",
            json={"type": "expense", "amount": 50.0, "date": "2026-05-26", "category_id": category_id},
        )
        txn_id = create_resp.json()["id"]
        response = await async_test_client.patch(
            f"/api/v1/accounts/{account_id}/transactions/{txn_id}", json={"amount": -1}
        )
        assert response.status_code == 422
