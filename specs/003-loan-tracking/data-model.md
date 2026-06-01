# Data Model: Loan Tracking

**Branch**: `003-loan-tracking` | **Date**: 2026-05-26

---

## New Entities

### Loan

Represents a lending relationship with a named borrower, tied to a source account. The outstanding balance is not stored — it is computed at read time from linked transactions.

| Column         | Type           | Constraints                          | Notes                                    |
|----------------|----------------|--------------------------------------|------------------------------------------|
| `id`           | UUID           | PK, default `gen_random_uuid()`      |                                          |
| `borrower_name`| VARCHAR(255)   | NOT NULL                             | Free text, no deduplication              |
| `account_id`   | UUID           | NOT NULL, FK → `accounts.id`         | Account used for all disbursements/repayments |
| `note`         | TEXT           | NULLABLE                             | Optional free-text note, max 500 chars   |
| `created_at`   | TIMESTAMP      | NOT NULL, `server_default=now()`     |                                          |
| `updated_at`   | TIMESTAMP      | NOT NULL, `server_default=now()`, `onupdate=now()` |                        |

**Computed field** (not stored): `outstanding_balance = SUM(amount WHERE type='expense') - SUM(amount WHERE type='income')` across all linked transactions.

**Relationships**:
- `account` → Account (many loans → one account)
- `transactions` → list[Transaction] (one loan → many transactions)

**Indexes**:
- PK on `id`
- Index on `account_id` (for account-loan lookups)

---

## Modified Entities

### Transaction (existing)

One new nullable column added. All existing columns and constraints unchanged.

| Column    | Type  | Constraints                                        | Notes                                              |
|-----------|-------|----------------------------------------------------|----------------------------------------------------|
| `loan_id` | UUID  | NULLABLE, FK → `loans.id` **ON DELETE CASCADE**   | Set for loan disbursements and repayments; null for all other transactions |

**ON DELETE CASCADE**: Deleting a loan automatically deletes all linked transactions via the database constraint, keeping account balances correct without application-level coordination.

**Discriminator logic** (application layer):
- A transaction with `loan_id IS NOT NULL` and `type='expense'` is a loan disbursement.
- A transaction with `loan_id IS NOT NULL` and `type='income'` is a loan repayment.
- A transaction with `loan_id IS NULL` is a regular income/expense or transfer leg.
- A transaction MUST NOT have both `loan_id IS NOT NULL` and `transfer_peer_id IS NOT NULL` (mutually exclusive).

**New relationship**:
- `loan` → Optional[Loan]

**New index**:
- Index on `loan_id` (for loan → transactions lookups)

---

## Migration

**File**: `backend/alembic/versions/004_add_loans.py`

**Operations** (upgrade):
1. `CREATE TABLE loans (id, borrower_name, account_id, note, created_at, updated_at)` with FK to `accounts`.
2. `ALTER TABLE transactions ADD COLUMN loan_id UUID NULLABLE REFERENCES loans(id) ON DELETE CASCADE`.
3. `CREATE INDEX idx_loans_account_id ON loans(account_id)`.
4. `CREATE INDEX idx_transactions_loan_id ON transactions(loan_id)`.

**Operations** (downgrade):
1. Drop index `idx_transactions_loan_id`.
2. Drop index `idx_loans_account_id`.
3. `ALTER TABLE transactions DROP COLUMN loan_id`.
4. `DROP TABLE loans`.

**Safety**: Column addition and new table are fully backward compatible. Existing data unaffected.

---

## Entity Relationship Summary

```
accounts (existing)
    │
    │ 1:N
    ▼
loans (NEW)
    │
    │ 1:N (cascade delete)
    ▼
transactions (existing, modified)
```

- One account can have many loans.
- One loan belongs to exactly one account.
- One loan has many transactions (disbursements + repayments).
- Each transaction belongs to at most one loan (`loan_id` nullable FK).
- A transaction that is a loan leg cannot also be a transfer leg (mutually exclusive discriminators).

---

## Validation Rules

| Entity      | Field            | Rule                                           |
|-------------|------------------|------------------------------------------------|
| Loan        | `borrower_name`  | Required, 1–255 chars                          |
| Loan        | `account_id`     | Must reference an existing account             |
| Loan create | initial amount   | Required, > 0, max 2 decimal places            |
| Loan create | initial date     | Required, valid date                           |
| Loan        | `note`           | Optional, max 500 chars                        |
| Disbursement| `amount`         | Required, > 0, max 2 decimal places            |
| Disbursement| `date`           | Required, valid date                           |
| Repayment   | `amount`         | Required, > 0, max 2 decimal places            |
| Repayment   | `date`           | Required, valid date                           |
| Transaction | `loan_id` + `transfer_peer_id` | MUST NOT both be non-null (app-level guard) |
