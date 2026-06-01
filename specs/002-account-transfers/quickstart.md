# Quickstart: Account Transfers Integration Scenarios

**Branch**: `002-account-transfers` | **Date**: 2026-05-26

---

## Scenario 1: Happy Path — Create Transfer

**Setup**: Two accounts exist. Account A has `initial_balance = 1000.00`. Account B has `initial_balance = 200.00`. No transactions.

**Steps**:
1. `POST /api/v1/accounts/{A}/transfers` with `{ destination_account_id: B, amount: 300.00, date: "2026-05-26" }`
2. `GET /api/v1/accounts/{A}` → `current_balance` = 700.00
3. `GET /api/v1/accounts/{B}` → `current_balance` = 500.00
4. `GET /api/v1/accounts/{A}/transactions` → one transaction, `type=expense`, `transfer_peer_id` non-null
5. `GET /api/v1/accounts/{B}/transactions` → one transaction, `type=income`, `transfer_peer_id` non-null

**Expected**: Balances correct, peer IDs cross-reference each other.

---

## Scenario 2: Edit Transfer Amount

**Setup**: Transfer of 300.00 exists between A and B (from Scenario 1).

**Steps**:
1. `PATCH /api/v1/accounts/{A}/transactions/{source_leg_id}` with `{ amount: 400.00 }`
2. `GET /api/v1/accounts/{A}` → `current_balance` = 600.00
3. `GET /api/v1/accounts/{B}` → `current_balance` = 600.00
4. `GET /api/v1/accounts/{B}/transactions` → destination leg also shows `amount = 400.00`

**Expected**: Both legs updated, balances recalculated.

---

## Scenario 3: Delete Transfer

**Setup**: Transfer of 300.00 exists between A and B.

**Steps**:
1. `DELETE /api/v1/accounts/{B}/transactions/{dest_leg_id}` (deleting from destination side)
2. `GET /api/v1/accounts/{A}` → `current_balance` = 1000.00
3. `GET /api/v1/accounts/{B}` → `current_balance` = 200.00
4. `GET /api/v1/accounts/{A}/transactions` → empty list
5. `GET /api/v1/accounts/{B}/transactions` → empty list

**Expected**: Both legs gone, balances fully restored.

---

## Scenario 4: Validation — Self-Transfer Rejected

**Steps**:
1. `POST /api/v1/accounts/{A}/transfers` with `{ destination_account_id: A, amount: 100.00, date: "2026-05-26" }`

**Expected**: `422 Unprocessable Entity`, no transactions created.

---

## Scenario 5: Validation — Missing Destination

**Steps**:
1. `POST /api/v1/accounts/{A}/transfers` with `{ destination_account_id: "non-existent-uuid", amount: 100.00, date: "2026-05-26" }`

**Expected**: `404 Not Found`, no transactions created.

---

## Scenario 6: Transfer Displayed in UI

**Setup**: Transfer leg exists in account A's transaction list.

**Expected UI behavior**:
- Row shows a transfer icon (e.g., `SwapHorizIcon`) instead of income/expense arrow.
- Row shows the name of the linked account (destination for source leg, source for destination leg).
- No category chip shown.
- Edit modal opens showing `amount`, `date`, `note` editable; destination account shown as read-only label.
