# Research: Account Transfers

**Branch**: `002-account-transfers` | **Date**: 2026-05-26

---

## Decision 1: Linked Transaction Storage Model

**Decision**: Self-referential FK — add `transfer_peer_id UUID NULLABLE` on the `transactions` table pointing to the counterpart transaction row.

**Rationale**:
- One Alembic revision (one column, one index) vs. a new `transfers` table requiring three migration objects.
- Peer lookup is a single `WHERE id = transaction.transfer_peer_id` — no extra joins.
- Atomicity is guaranteed by the service layer (both rows created/updated/deleted inside a single `session.begin()` block), not by the schema — the same pattern used for all cross-row invariants in this codebase.
- Cascade deletes are handled explicitly in `TransferService.delete_transfer()`, which also deletes both rows. The FK uses `ON DELETE SET NULL` as a safety net against edge-case orphaning, not as the primary delete path.

**Alternatives considered**:
- Separate `transfers` table: cleaner structural cascade, but introduces an extra join on every transaction read and doubles migration complexity for no benefit at this scale (≤50k transactions, single user).

---

## Decision 2: Transaction Type Extension

**Decision**: Extend the `type` field to include `transfer` as a valid value. The DB CHECK constraint changes from `type IN ('income', 'expense')` to `type IN ('income', 'expense', 'transfer')`. The `TransactionType` Python enum gains a `transfer` member.

**Rationale**:
- Transfer legs need to be distinguishable from regular income/expense. Using `transfer_peer_id IS NOT NULL` as the discriminator would be an implicit convention; making `type = 'transfer'` explicit is more readable and filterable.
- The balance computation query uses `CASE WHEN type = 'income'` and `CASE WHEN type = 'expense'` — transfer legs do NOT contribute to balance directly via type matching. Instead, the transfer expense leg (type=`expense`) on the source account and the transfer income leg (type=`income`) on the destination account contribute naturally via the existing balance formula. This means **the balance computation query requires no changes**.
- The DB column is `String(8)` (up from `String(7)` to accommodate "transfer").

**Alternatives considered**:
- Keep type as `income`/`expense` for transfer legs and use `transfer_peer_id IS NOT NULL` as the sole discriminator: works for balance computation but conflates transfer income/expense legs with regular ones in display logic; harder to filter "show only transfers".

---

## Decision 3: Category Nullability for Transfer Legs

**Decision**: Make `category_id` nullable at the DB level. Enforce "required for income/expense, forbidden for transfer" at the application layer (Pydantic `model_validator` in the create schema + service guard). No DB CHECK constraint for this rule.

**Rationale**:
- SQLAlchemy async surfaces `CheckViolationError` as a raw `asyncpg` exception that requires manual catching and re-raising as HTTP 422. Application-layer Pydantic validation fires before the DB is touched and integrates with FastAPI's existing 422 error format.
- Pydantic `model_validator(mode='after')` is the correct hook: validate that `category_id` is present when type is `income`/`expense`, and absent when type is `transfer`.

---

## Decision 4: New API Surface for Transfers

**Decision**: Add a dedicated `POST /api/v1/accounts/{account_id}/transfers` endpoint handled by a new `TransferService`. Update existing `PATCH` and `DELETE` endpoints to detect and propagate changes to transfer peers via the same service.

**Rationale**:
- Transfer creation has different semantics from regular transaction creation (two rows, different required fields). A dedicated endpoint with a `TransferCreate` schema makes the contract unambiguous.
- Update and delete retain the same URLs (per account + transaction_id) — the service layer checks `transfer_peer_id` and cascades. No new URL needed for update/delete; the caller doesn't need to know if a transaction is a transfer leg.
- `TransferService` is a new class (SRP) that depends on `TransactionRepository` and `AccountRepository` — mirrors the existing DI pattern.

---

## Decision 5: Frontend Transfer UI

**Decision**: Extend `TransactionFormModal` with a third toggle option ("Transfer"). When selected, hide the category selector and show a destination account selector (fetches from existing `getAccounts()` service, filters out source account). Update `TransactionRow` to display a `SwapHoriz` icon and the linked account name when `transferPeerId` is non-null.

**Rationale**:
- Re-uses existing MUI toggle button group pattern from the income/expense type selector — consistent with Principle IV (UX Consistency).
- No new modal or page needed; the form modal is the established entry point for all transaction operations.
- The existing `camelizeKeys` interceptor in `apiClient.ts` will correctly transform `transfer_peer_id` → `transferPeerId` and new fields automatically.
