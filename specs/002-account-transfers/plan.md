# Implementation Plan: Account Transfers

**Branch**: `002-account-transfers` | **Date**: 2026-05-26
**Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/002-account-transfers/spec.md`

---

## Summary

Add transfer transactions to the existing expense account manager. A transfer moves funds between two accounts by atomically creating two linked transaction rows — an expense leg on the source account and an income leg on the destination — connected via a self-referential `transfer_peer_id` FK. The balance computation query requires no changes (expense/income types handle it naturally). The UI extends the existing `TransactionFormModal` with a "Transfer" toggle and a destination account selector. Edits and deletes automatically propagate to both legs via a new `TransferService`.

---

## Technical Context

**Language/Version**: Python 3.12 (backend); TypeScript 5.x / Node.js 20 (frontend)

**Primary Dependencies**:
- Backend: FastAPI, SQLAlchemy 2.0 (async), asyncpg, Alembic, Pydantic v2
- Frontend: React 18, Vite 5, MUI v6, TanStack Query v5

**Storage**: PostgreSQL 16 — one Alembic migration (003): add `transfer_peer_id` nullable FK column, make `category_id` nullable

**Testing**:
- Backend unit: pytest (mocked repositories, no DB)
- Backend integration: Docker-managed PostgreSQL via `backend/scripts/run_integration_tests.sh`
- Frontend: Vitest, React Testing Library

**Target Platform**: Same as feature 001 (desktop browsers, Docker Compose)

**Performance Goals**: Transfer creation < 500ms p95; no additional query joins vs. existing transaction reads

**Constraints**: Atomicity required for create/update/delete; `category_id` nullable only for transfer legs (application-layer enforcement); balance computation formula unchanged; no new DB tables

**Scale/Scope**: Additive change; existing transaction list, pagination, and filtering unaffected

---

## Constitution Check

### Pre-Phase 0 Check

| Principle | Status | Evidence |
|-----------|--------|---------|
| I. Code Quality | ✅ PASS | `TransferService` has single responsibility; atomicity via `session.begin()`; all error paths raise `HTTPException` at API boundary |
| II. Code Readability | ✅ PASS | `transfer_peer_id` is domain-accurate; `TransferService` mirrors existing naming; no magic strings — `TransactionType` enum reused |
| III. SOLID Principles | ✅ PASS | SRP: new `TransferService` separate from `TransactionService`; DIP: injected repositories; OCP: existing `TransactionService` unmodified — new behaviour in new class |
| IV. UX Consistency | ✅ PASS | Transfer toggle uses existing `ToggleButtonGroup` pattern; `TransactionRow` gains conditional render — same component, no new page; existing error/loading/empty states reused |
| V. Testing Standards | ✅ PASS | TDD: unit tests written before service implementation; integration tests cover create/edit/delete transfer scenarios; contract tests cover `POST /transfers` |

**GATE RESULT: ALL PASS — Phase 0 research may proceed.**

### Post-Phase 1 Re-check

Self-referential FK adds one nullable column and one index — minimal schema change. Application-layer category enforcement is consistent with existing Pydantic validation pattern. `TransferService` follows DIP with no new abstractions beyond existing repository interfaces.

**GATE RESULT: ALL PASS — Implementation may proceed.**

---

## Project Structure

### Documentation (this feature)

```text
specs/002-account-transfers/
├── plan.md              ← this file
├── research.md          ← Phase 0 output
├── data-model.md        ← Phase 1 output
├── quickstart.md        ← Phase 1 output
├── contracts/
│   └── api.md           ← Phase 1 output
└── tasks.md             ← Phase 2 output (/speckit-tasks)
```

### Backend changes (additive to existing structure)

```text
backend/
├── app/
│   ├── models/
│   │   └── transaction.py               ← add transfer_peer_id column; category_id nullable
│   ├── repositories/
│   │   └── transaction_repository.py    ← add delete_by_id(); load transfer_peer in queries
│   ├── schemas/
│   │   └── transaction.py               ← category optional; add TransferCreate, TransferUpdate,
│   │                                       TransferRead; transfer fields on TransactionRead
│   ├── services/
│   │   ├── transaction_service.py       ← add delete_transaction(); PATCH cascades to peer
│   │   └── transfer_service.py          ← NEW: create/update/delete transfer
│   └── api/v1/
│       └── transactions.py              ← add DELETE endpoint; add POST /transfers endpoint
├── alembic/versions/
│   └── 003_add_transfer_peer.py         ← NEW migration
└── tests/
    ├── unit/services/
    │   └── test_transfer_service.py     ← NEW
    └── integration/
        └── test_transfers.py            ← NEW
```

### Frontend changes (additive to existing structure)

```text
frontend/src/
├── types/
│   └── transaction.ts           ← category → nullable; add transferPeerId, transferPeerAccountId
├── services/
│   ├── transactionService.ts    ← add deleteTransaction(), createTransfer()
│   └── transferService.ts       ← NEW: createTransfer() API call
├── hooks/
│   └── useTransactions.ts       ← add useCreateTransfer(), useDeleteTransaction()
└── components/transactions/
    ├── TransactionFormModal.tsx  ← add Transfer toggle; destination selector; read-only peer in edit
    └── TransactionRow.tsx        ← conditional transfer indicator (SwapHorizIcon + peer account name)
```

**Structure Decision**: Web application (Option 2). Existing `backend/` and `frontend/` trees extended additively. No new directories; one new service file per layer.

---

## Key Implementation Details

### Migration 003 (`003_add_transfer_peer.py`)

```sql
ALTER TABLE transactions ALTER COLUMN category_id DROP NOT NULL;
ALTER TABLE transactions
    ADD COLUMN transfer_peer_id UUID REFERENCES transactions(id) ON DELETE SET NULL;
CREATE INDEX idx_transactions_transfer_peer
    ON transactions(transfer_peer_id) WHERE transfer_peer_id IS NOT NULL;
```

No change to `type` column, CHECK constraint, or String length. Transfer legs store `type = 'expense'` (source) and `type = 'income'` (destination). Balance computation query unchanged.

### TransferService.create_transfer (atomicity pattern)

```python
async with self._session.begin():
    expense_leg = Transaction(account_id=source_id, type="expense",
                              amount=data.amount, date=data.date, note=data.note)
    income_leg  = Transaction(account_id=data.destination_account_id, type="income",
                              amount=data.amount, date=data.date, note=data.note)
    self._session.add_all([expense_leg, income_leg])
    await self._session.flush()          # assign PKs without committing
    expense_leg.transfer_peer_id = income_leg.id
    income_leg.transfer_peer_id  = expense_leg.id
    # session.begin() commits on __aexit__
```

### Frontend — detecting transfer legs

A transaction is a transfer leg when `transaction.transferPeerId !== null`. The `TransactionRow` component conditionally renders a `SwapHorizIcon` and the peer account name (resolved from `transferPeerAccountId` via the accounts list already in TanStack Query cache). No additional API call needed for display.

---

## Complexity Tracking

No constitution violations requiring justification.
