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


async def _get_loan(client: AsyncClient, loan_id: str) -> dict:
    resp = await client.get(f"/api/v1/loans/{loan_id}")
    assert resp.status_code == 200
    return resp.json()


class TestCreateLoan:
    async def test_create_loan_updates_balance_and_creates_transaction(self, async_test_client: AsyncClient):
        account = await _create_account(async_test_client, "Checking", "1000.00")

        resp = await async_test_client.post(
            "/api/v1/loans",
            json={
                "borrower_name": "Alice",
                "account_id": account["id"],
                "amount": "500.00",
                "date": "2026-05-26",
            },
        )
        assert resp.status_code == 201
        loan = resp.json()
        assert loan["outstanding_balance"] == "500.00"
        assert loan["borrower_name"] == "Alice"

        acc = await _get_account(async_test_client, account["id"])
        assert Decimal(acc["current_balance"]) == Decimal("500.00")

        txns = await _get_transactions(async_test_client, account["id"])
        assert len(txns) == 1
        assert txns[0]["type"] == "expense"
        assert txns[0]["loan_id"] == loan["id"]
        assert Decimal(txns[0]["amount"]) == Decimal("500.00")

    async def test_create_loan_missing_borrower_name_returns_422(self, async_test_client: AsyncClient):
        account = await _create_account(async_test_client, "Savings", "500.00")
        resp = await async_test_client.post(
            "/api/v1/loans",
            json={"account_id": account["id"], "amount": "100.00", "date": "2026-05-26"},
        )
        assert resp.status_code == 422

    async def test_create_loan_account_not_found_returns_404(self, async_test_client: AsyncClient):
        resp = await async_test_client.post(
            "/api/v1/loans",
            json={
                "borrower_name": "Bob",
                "account_id": str(uuid.uuid4()),
                "amount": "100.00",
                "date": "2026-05-26",
            },
        )
        assert resp.status_code == 404


class TestAddDisbursement:
    async def test_add_disbursement_increases_loan_balance(self, async_test_client: AsyncClient):
        account = await _create_account(async_test_client, "Checking D", "1000.00")

        create_resp = await async_test_client.post(
            "/api/v1/loans",
            json={"borrower_name": "Alice", "account_id": account["id"], "amount": "500.00", "date": "2026-05-26"},
        )
        loan_id = create_resp.json()["id"]

        disburse_resp = await async_test_client.post(
            f"/api/v1/loans/{loan_id}/disbursements",
            json={"amount": "200.00", "date": "2026-06-01"},
        )
        assert disburse_resp.status_code == 201
        updated = disburse_resp.json()
        assert Decimal(updated["outstanding_balance"]) == Decimal("700.00")
        assert updated["transaction_count"] == 2

        acc = await _get_account(async_test_client, account["id"])
        assert Decimal(acc["current_balance"]) == Decimal("300.00")


class TestAddRepayment:
    async def test_add_repayment_decreases_loan_balance(self, async_test_client: AsyncClient):
        account = await _create_account(async_test_client, "Checking R", "1000.00")

        create_resp = await async_test_client.post(
            "/api/v1/loans",
            json={"borrower_name": "Alice", "account_id": account["id"], "amount": "700.00", "date": "2026-05-26"},
        )
        loan_id = create_resp.json()["id"]

        repay_resp = await async_test_client.post(
            f"/api/v1/loans/{loan_id}/repayments",
            json={"amount": "300.00", "date": "2026-07-01"},
        )
        assert repay_resp.status_code == 201
        updated = repay_resp.json()
        assert Decimal(updated["outstanding_balance"]) == Decimal("400.00")
        assert updated["transaction_count"] == 2

        acc = await _get_account(async_test_client, account["id"])
        assert Decimal(acc["current_balance"]) == Decimal("600.00")


class TestLoanBalanceOnTransactionEdit:
    async def test_edit_transaction_amount_updates_loan_balance(self, async_test_client: AsyncClient):
        account = await _create_account(async_test_client, "Checking Edit", "1000.00")

        create_resp = await async_test_client.post(
            "/api/v1/loans",
            json={"borrower_name": "Alice", "account_id": account["id"], "amount": "500.00", "date": "2026-05-26"},
        )
        loan_id = create_resp.json()["id"]

        txns = await _get_transactions(async_test_client, account["id"])
        tx_id = txns[0]["id"]

        patch_resp = await async_test_client.patch(
            f"/api/v1/accounts/{account['id']}/transactions/{tx_id}",
            json={"amount": "600.00"},
        )
        assert patch_resp.status_code == 200

        loan = await _get_loan(async_test_client, loan_id)
        assert Decimal(loan["outstanding_balance"]) == Decimal("600.00")

        acc = await _get_account(async_test_client, account["id"])
        assert Decimal(acc["current_balance"]) == Decimal("400.00")

    async def test_delete_linked_transaction_recalculates_loan_balance(self, async_test_client: AsyncClient):
        account = await _create_account(async_test_client, "Checking Del Tx", "1000.00")

        create_resp = await async_test_client.post(
            "/api/v1/loans",
            json={"borrower_name": "Alice", "account_id": account["id"], "amount": "500.00", "date": "2026-05-26"},
        )
        loan_id = create_resp.json()["id"]

        disburse_resp = await async_test_client.post(
            f"/api/v1/loans/{loan_id}/disbursements",
            json={"amount": "200.00", "date": "2026-06-01"},
        )
        assert disburse_resp.json()["outstanding_balance"] == "700.00"

        txns = await _get_transactions(async_test_client, account["id"])
        tx_200 = next(t for t in txns if Decimal(t["amount"]) == Decimal("200.00"))

        del_resp = await async_test_client.delete(
            f"/api/v1/accounts/{account['id']}/transactions/{tx_200['id']}"
        )
        assert del_resp.status_code == 204

        loan = await _get_loan(async_test_client, loan_id)
        assert Decimal(loan["outstanding_balance"]) == Decimal("500.00")
        assert loan["transaction_count"] == 1

        acc = await _get_account(async_test_client, account["id"])
        assert Decimal(acc["current_balance"]) == Decimal("500.00")


class TestDeleteLoan:
    async def test_delete_loan_removes_loan_and_transactions_and_restores_balance(
        self, async_test_client: AsyncClient
    ):
        account = await _create_account(async_test_client, "Checking Del", "1000.00")

        create_resp = await async_test_client.post(
            "/api/v1/loans",
            json={"borrower_name": "Alice", "account_id": account["id"], "amount": "500.00", "date": "2026-05-26"},
        )
        loan_id = create_resp.json()["id"]

        del_resp = await async_test_client.delete(f"/api/v1/loans/{loan_id}")
        assert del_resp.status_code == 204

        loans_resp = await async_test_client.get("/api/v1/loans")
        loans = [l for l in loans_resp.json() if l["id"] == loan_id]
        assert len(loans) == 0

        txns = await _get_transactions(async_test_client, account["id"])
        assert len(txns) == 0

        acc = await _get_account(async_test_client, account["id"])
        assert Decimal(acc["current_balance"]) == Decimal("1000.00")
