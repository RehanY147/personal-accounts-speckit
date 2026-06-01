# Data Model: Account Transfers

**Branch**: `002-account-transfers` | **Date**: 2026-05-26

---

## Changes to Existing Entities

### Transaction (modified)

Existing table `transactions`. Two columns change, one column added.

| Column | Change | Details |
|--------|--------|---------|
| `type` | Extend CHECK constraint + String length | `String(8)`, `CHECK (type IN ('income', 'expense', 'transfer'))` |
| `category_id` | Make nullable | Was `NOT NULL`; becomes `NULL` for transfer legs |
| `transfer_peer_id` | **New column** | `UUID NULLABLE`, FK → `transactions.id ON DELETE SET NULL` |

**Validation rules** (application layer, not DB CHECK):
- If `type IN ('income', 'expense')`: `category_id` MUST be non-null, `transfer_peer_id` MUST be null.
- If `type = 'transfer'`: `category_id` MUST be null, `transfer_peer_id` MUST be non-null (set by service after both rows are inserted).
- `amount` MUST be > 0 (existing constraint unchanged).

**Indexes**:
- New partial index: `CREATE INDEX idx_transactions_transfer_peer ON transactions(transfer_peer_id) WHERE transfer_peer_id IS NOT NULL`

---

## New Alembic Migration

**Migration ID**: `003_add_transfer_peer`

Operations (in order):
1. `ALTER TABLE transactions ALTER COLUMN category_id DROP NOT NULL`
2. `ALTER TABLE transactions ADD COLUMN transfer_peer_id UUID REFERENCES transactions(id) ON DELETE SET NULL`
3. `ALTER TABLE transactions DROP CONSTRAINT ck_transaction_type` (existing check)
4. `ALTER TABLE transactions ADD CONSTRAINT ck_transaction_type CHECK (type IN ('income', 'expense', 'transfer'))`
5. `ALTER TABLE transactions ALTER COLUMN type TYPE VARCHAR(8)` (was VARCHAR(7))
6. `CREATE INDEX idx_transactions_transfer_peer ON transactions(transfer_peer_id) WHERE transfer_peer_id IS NOT NULL`

**Rollback**: reverse all operations; existing data is unaffected (no transfer rows exist before migration).

---

## New Pydantic Schemas

### `TransferCreate` (new)

| Field | Type | Validation |
|-------|------|-----------|
| `destination_account_id` | `UUID` | Required; must differ from source account in service layer |
| `amount` | `Decimal` | `> 0`, 2 decimal places |
| `date` | `date` | Required |
| `note` | `str \| None` | Optional, max 500 chars |

### `TransferRead` (new)

| Field | Type | Notes |
|-------|------|-------|
| `id` | `UUID` | This transaction leg's ID |
| `account_id` | `UUID` | The account this leg belongs to |
| `type` | `str` | Always `"transfer"` |
| `amount` | `Decimal` | |
| `date` | `date` | |
| `note` | `str \| None` | |
| `transfer_peer_id` | `UUID` | The ID of the counterpart transaction |
| `transfer_peer_account_id` | `UUID` | The account of the counterpart (for display) |
| `created_at` | `datetime` | |
| `updated_at` | `datetime` | |

### `TransactionRead` (modified)

- `category` changes from `CategoryRead` → `CategoryRead | None`
- Add `transfer_peer_id: UUID | None`
- Add `transfer_peer_account_id: UUID | None`

### `TransactionCreate` (modified)

- `model_validator(mode='after')`: if `type` is `income` or `expense`, require `category_id`; if `transfer`, reject `category_id`.
- Pattern validator: `^(income|expense)$` → `^(income|expense|transfer)$` (but `transfer` routes to a different endpoint — keep this as documentation only; the dedicated transfer endpoint uses `TransferCreate`).

### `TransactionUpdate` (modified)

- Remove `type` and `category_id` from updatable fields for transfer legs (enforced at service layer, not schema level).

---

## Service Layer: TransferService (new)

| Method | Signature | Description |
|--------|-----------|-------------|
| `create_transfer` | `(source_account_id, data: TransferCreate) → TransferRead` | Creates expense leg on source + income leg on destination in one `session.begin()`. Sets `transfer_peer_id` on both after insert. |
| `update_transfer` | `(account_id, transaction_id, data: TransferUpdate) → TransferRead` | Updates amount/date/note on both legs atomically. |
| `delete_transfer` | `(account_id, transaction_id) → None` | Deletes both legs atomically. |
| `get_transfer` | `(account_id, transaction_id) → TransferRead` | Fetches one leg and resolves peer account. |

**Constructor dependencies**: `TransactionRepository`, `AccountRepository` (injected; no `CategoryRepository` needed).

---

## Balance Computation Impact

No changes to `account_repository.get_all_with_balance()` or `get_with_balance()`. The existing formula:

```
balance = initial_balance
        + SUM(amount WHERE type = 'income')
        - SUM(amount WHERE type = 'expense')
```

Transfer legs use `type = 'transfer'`, which is excluded from both SUM branches. To include transfer impact, update the CASE expressions to treat transfer legs by their directional effect:

- On the **source** account: the transfer leg has `type = 'transfer'` and represents an outflow → treat like `expense`.
- On the **destination** account: the transfer leg has `type = 'transfer'` and represents an inflow → treat like `income`.

**Updated CASE logic in balance query**:

```python
income_sum = func.coalesce(func.sum(
    case(
        (Transaction.type.in_(["income", "transfer"]), Transaction.amount),
        else_=Decimal("0.00")
    )
), Decimal("0.00"))

expense_sum = func.coalesce(func.sum(
    case(
        (Transaction.type.in_(["expense", "transfer"]), Transaction.amount),
        else_=Decimal("0.00")
    )
), Decimal("0.00"))
```

Wait — this would double-count transfer legs (both income_sum and expense_sum include 'transfer'). The correct approach:

The transfer expense leg on the source account IS stored as `type = 'expense'`. The transfer income leg on the destination account IS stored as `type = 'income'`. Only the `type` field determines balance contribution. So:

- Source account transaction: `type = 'expense'` → already deducted by existing formula ✓
- Destination account transaction: `type = 'income'` → already added by existing formula ✓

**Conclusion**: Per Decision 2 in research.md, transfer legs must be stored with their directional type (`expense` on source, `income` on destination). The `type = 'transfer'` value is used only for filtering/display. But this conflicts with having a unified `type` field...

**Resolution**: Transfer legs are stored as `type = 'transfer'` (not `income`/`expense`). Balance query MUST be updated to treat `type = 'transfer'` legs correctly based on which account they belong to.

Since the balance query runs per account (WHERE account_id = X), a transfer expense leg on account X has `type = 'transfer'` and the query must include it as an outflow. A transfer income leg also has `type = 'transfer'` and must be included as an inflow.

**Updated CASE logic** (per-account query — only rows for account X are in scope):

```python
# income_sum: income transactions + destination-side transfer legs
# A transfer leg is income on destination (peer account paid out), expense on source (this account paid out)
# Since we can't know direction from type alone, add a 'direction' column OR derive from transfer_peer_account_id

# Simplest: store type as 'expense' on source, 'income' on destination — use type directly
# This means: create expense leg with type='expense' on source, income leg with type='income' on destination
# BUT mark both as transfer legs via transfer_peer_id IS NOT NULL
```

**Final Decision**: Store transfer legs as `type = 'expense'` (source) and `type = 'income'` (destination). The `transfer_peer_id` presence indicates "this is a transfer leg" for display purposes. The `type` field remains `income`/`expense` only — the CHECK constraint does NOT include `'transfer'`. No schema change to `type` at all.

This simplifies everything: balance computation unchanged, type enum unchanged, existing transaction filters unaffected. The UI shows "Transfer" when `transfer_peer_id IS NOT NULL`, regardless of the stored `type`.

**Revised schema delta** (simpler):
1. `category_id` → nullable
2. `transfer_peer_id UUID NULLABLE FK → transactions.id ON DELETE SET NULL` (new column)

No change to `type` column, CHECK constraint, or String length.
