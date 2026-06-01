import uuid
from decimal import Decimal
import pytest
from httpx import AsyncClient


pytestmark = pytest.mark.integration


async def _create_account(client: AsyncClient, name: str, balance: str) -> dict:
    resp = await client.post("/api/v1/accounts", json={"name": name, "initial_balance": balance})
    assert resp.status_code == 201
    return resp.json()


async def _get_account(client: AsyncClient, account_id: str) -> dict:
    resp = await client.get(f"/api/v1/accounts/{account_id}")
    assert resp.status_code == 200
    return resp.json()


async def _get_transactions(client: AsyncClient, account_id: str) -> list:
    resp = await client.get(f"/api/v1/accounts/{account_id}/transactions")
    assert resp.status_code == 200
    return resp.json()["items"]


class TestCreateTransfer:
    async def test_create_transfer_updates_both_balances(self, async_test_client: AsyncClient):
        account_a = await _create_account(async_test_client, "Account A", "1000.00")
        account_b = await _create_account(async_test_client, "Account B", "200.00")

        resp = await async_test_client.post(
            f"/api/v1/accounts/{account_a['id']}/transfers",
            json={
                "destination_account_id": account_b["id"],
                "amount": "300.00",
                "date": "2026-05-26",
            },
        )
        assert resp.status_code == 201
        source_leg = resp.json()
        assert source_leg["transfer_peer_id"] is not None
        assert source_leg["type"] == "expense"

        a = await _get_account(async_test_client, account_a["id"])
        b = await _get_account(async_test_client, account_b["id"])
        assert Decimal(a["current_balance"]) == Decimal("700.00")
        assert Decimal(b["current_balance"]) == Decimal("500.00")

        txns_a = await _get_transactions(async_test_client, account_a["id"])
        txns_b = await _get_transactions(async_test_client, account_b["id"])
        assert len(txns_a) == 1
        assert len(txns_b) == 1
        assert txns_a[0]["transfer_peer_id"] == txns_b[0]["id"]
        assert txns_b[0]["transfer_peer_id"] == txns_a[0]["id"]

    async def test_create_transfer_self_transfer_returns_422(self, async_test_client: AsyncClient):
        account = await _create_account(async_test_client, "Solo Account", "500.00")
        resp = await async_test_client.post(
            f"/api/v1/accounts/{account['id']}/transfers",
            json={
                "destination_account_id": account["id"],
                "amount": "100.00",
                "date": "2026-05-26",
            },
        )
        assert resp.status_code == 422

    async def test_create_transfer_missing_destination_returns_404(self, async_test_client: AsyncClient):
        account = await _create_account(async_test_client, "Source Account", "500.00")
        resp = await async_test_client.post(
            f"/api/v1/accounts/{account['id']}/transfers",
            json={
                "destination_account_id": str(uuid.uuid4()),
                "amount": "100.00",
                "date": "2026-05-26",
            },
        )
        assert resp.status_code == 404


class TestUpdateTransfer:
    async def test_update_transfer_syncs_both_legs(self, async_test_client: AsyncClient):
        account_a = await _create_account(async_test_client, "A Update", "1000.00")
        account_b = await _create_account(async_test_client, "B Update", "200.00")

        create_resp = await async_test_client.post(
            f"/api/v1/accounts/{account_a['id']}/transfers",
            json={"destination_account_id": account_b["id"], "amount": "300.00", "date": "2026-05-26"},
        )
        source_leg_id = create_resp.json()["id"]

        patch_resp = await async_test_client.patch(
            f"/api/v1/accounts/{account_a['id']}/transactions/{source_leg_id}",
            json={"amount": "400.00"},
        )
        assert patch_resp.status_code == 200

        txns_b = await _get_transactions(async_test_client, account_b["id"])
        assert Decimal(txns_b[0]["amount"]) == Decimal("400.00")

        a = await _get_account(async_test_client, account_a["id"])
        b = await _get_account(async_test_client, account_b["id"])
        assert Decimal(a["current_balance"]) == Decimal("600.00")
        assert Decimal(b["current_balance"]) == Decimal("600.00")


class TestDeleteTransfer:
    async def test_delete_transfer_removes_both_legs_and_restores_balances(self, async_test_client: AsyncClient):
        account_a = await _create_account(async_test_client, "A Delete", "1000.00")
        account_b = await _create_account(async_test_client, "B Delete", "200.00")

        create_resp = await async_test_client.post(
            f"/api/v1/accounts/{account_a['id']}/transfers",
            json={"destination_account_id": account_b["id"], "amount": "300.00", "date": "2026-05-26"},
        )
        dest_leg_id = create_resp.json()["transfer_peer_id"]

        del_resp = await async_test_client.delete(
            f"/api/v1/accounts/{account_b['id']}/transactions/{dest_leg_id}"
        )
        assert del_resp.status_code == 204

        txns_a = await _get_transactions(async_test_client, account_a["id"])
        txns_b = await _get_transactions(async_test_client, account_b["id"])
        assert len(txns_a) == 0
        assert len(txns_b) == 0

        a = await _get_account(async_test_client, account_a["id"])
        b = await _get_account(async_test_client, account_b["id"])
        assert Decimal(a["current_balance"]) == Decimal("1000.00")
        assert Decimal(b["current_balance"]) == Decimal("200.00")
