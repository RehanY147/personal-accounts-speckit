# Quickstart: Loan Tracking Integration Scenarios

**Branch**: `003-loan-tracking` | **Date**: 2026-05-26

---

## Scenario 1: Happy Path — Create Loan

**Setup**: One account exists with `initial_balance = 1000.00`. No loans, no transactions.

**Steps**:
1. `POST /api/v1/loans` with `{ "borrower_name": "Alice", "account_id": "{account_id}", "amount": "500.00", "date": "2026-05-26" }`
2. `GET /api/v1/loans` → loan listed with `outstanding_balance = 500.00`
3. `GET /api/v1/accounts/{account_id}` → `current_balance = 500.00` (initial 1000 - expense 500)
4. `GET /api/v1/accounts/{account_id}/transactions` → one expense transaction, `loan_id` non-null, `type = expense`

**Expected**: Loan created, account balance reduced, transaction visible and linked.

---

## Scenario 2: Add Disbursement — Loan Balance Increases

**Setup**: Loan from Scenario 1 exists. `outstanding_balance = 500.00`.

**Steps**:
1. `POST /api/v1/loans/{loan_id}/disbursements` with `{ "amount": "200.00", "date": "2026-06-01" }`
2. `GET /api/v1/loans/{loan_id}` → `outstanding_balance = 700.00`, `transaction_count = 2`
3. `GET /api/v1/accounts/{account_id}` → `current_balance = 300.00` (1000 - 500 - 200)

**Expected**: Loan balance increases, account balance decreases, new expense transaction linked.

---

## Scenario 3: Record Repayment — Loan Balance Decreases

**Setup**: Loan with `outstanding_balance = 700.00` from Scenario 2.

**Steps**:
1. `POST /api/v1/loans/{loan_id}/repayments` with `{ "amount": "300.00", "date": "2026-07-01" }`
2. `GET /api/v1/loans/{loan_id}` → `outstanding_balance = 400.00`, `transaction_count = 3`
3. `GET /api/v1/accounts/{account_id}` → `current_balance = 600.00` (1000 - 500 - 200 + 300)

**Expected**: Loan balance decreases, account balance increases, new income transaction linked.

---

## Scenario 4: Edit Linked Transaction — Loan Balance Updates

**Setup**: Loan from Scenario 1 only (single $500 disbursement). `outstanding_balance = 500.00`.

**Steps**:
1. `GET /api/v1/accounts/{account_id}/transactions` → find the loan disbursement transaction ID
2. `PATCH /api/v1/accounts/{account_id}/transactions/{tx_id}` with `{ "amount": "600.00" }`
3. `GET /api/v1/loans/{loan_id}` → `outstanding_balance = 600.00`
4. `GET /api/v1/accounts/{account_id}` → `current_balance = 400.00` (1000 - 600)

**Expected**: Loan balance reflects the updated transaction amount automatically.

---

## Scenario 5: Delete Loan — Both Loan and Transactions Removed

**Setup**: Loan from Scenario 1 (one $500 disbursement). Account balance = 500.00.

**Steps**:
1. `DELETE /api/v1/loans/{loan_id}` → `204 No Content`
2. `GET /api/v1/loans` → empty list
3. `GET /api/v1/accounts/{account_id}` → `current_balance = 1000.00` (fully restored)
4. `GET /api/v1/accounts/{account_id}/transactions` → empty list

**Expected**: Loan deleted, linked transaction deleted, account balance fully restored.

---

## Scenario 6: Delete Linked Transaction Independently — Loan Balance Recalculates

**Setup**: Loan with `outstanding_balance = 700.00` (500 disbursement + 200 disbursement). Account balance = 300.00.

**Steps**:
1. Find the $200 disbursement transaction ID from `GET /api/v1/accounts/{account_id}/transactions`
2. `DELETE /api/v1/accounts/{account_id}/transactions/{tx_id}` → `204 No Content`
3. `GET /api/v1/loans/{loan_id}` → `outstanding_balance = 500.00`, `transaction_count = 1`
4. `GET /api/v1/accounts/{account_id}` → `current_balance = 500.00`

**Expected**: Loan remains, balance recalculates without the deleted transaction. Account balance also corrects.

---

## Scenario 7: Validation — Missing Borrower Name

**Steps**:
1. `POST /api/v1/loans` with `{ "account_id": "{account_id}", "amount": "500.00", "date": "2026-05-26" }` (no `borrower_name`)

**Expected**: `422 Unprocessable Entity`, no loan or transaction created.

---

## Scenario 8: Validation — Account Not Found

**Steps**:
1. `POST /api/v1/loans` with `{ "borrower_name": "Bob", "account_id": "non-existent-uuid", "amount": "100.00", "date": "2026-05-26" }`

**Expected**: `404 Not Found`, no loan or transaction created.

---

## Scenario 9: UI — Loan Transactions Visible in Account Transaction List

**Setup**: Loan disbursement and repayment exist for an account.

**Expected UI behavior**:
- Both transactions appear in the account's transaction list.
- Each transaction shows a visual loan indicator (e.g., badge or icon) linking to the borrower name.
- Regular transaction edit form (edit existing) shows the loan association as read-only; user can still edit amount/date/note.
- Deleting a loan-linked transaction from the account view shows a warning: "This transaction is linked to a loan. Deleting it will affect the loan balance."
