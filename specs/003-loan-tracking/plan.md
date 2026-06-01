# Implementation Plan: Loan Tracking

**Branch**: `003-loan-tracking` | **Date**: 2026-05-26 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/003-loan-tracking/spec.md`

## Summary

Add a dedicated Loans page where users can lend money from their accounts to named borrowers, track disbursements and repayments, and see a live outstanding balance. A loan is linked to an account and creates expense/income transactions; outstanding balance is computed dynamically by aggregating linked transactions. Implementation extends the existing FastAPI + SQLAlchemy + React + MUI stack with a new `loans` table, a nullable `loan_id` FK on `transactions`, a `LoanService`, dedicated REST endpoints, and a new frontend Loans page.

## Technical Context

**Language/Version**: Python 3.12 (backend), TypeScript 5 (frontend)

**Primary Dependencies**: FastAPI, SQLAlchemy 2.0 async, asyncpg, Pydantic v2, Alembic (backend) | React 18, MUI v6, TanStack Query v5, React Router v6, Vite 5 (frontend)

**Storage**: PostgreSQL 16 (existing)

**Testing**: pytest + httpx AsyncClient (backend unit + integration)

**Target Platform**: Docker Compose (development), Linux server

**Project Type**: Full-stack web application (REST API + SPA)

**Performance Goals**: Standard web app; loan list query with balance aggregation < 500ms for up to 1000 loans.

**Constraints**: Balance always computed (never stored). Loan delete atomic — all linked transactions removed in same DB transaction via `ON DELETE CASCADE`. `loan_id` and `transfer_peer_id` mutually exclusive on a transaction.

**Scale/Scope**: Single-user application; < 100 loans expected.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Pre-Phase-0 Check

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Code Quality | ✅ PASS | `LoanService` handles all business logic; `LoanRepository` handles data access; no silent failures — all service methods raise `HTTPException` on invalid state |
| II. Code Readability | ✅ PASS | Naming follows existing conventions; no magic values; functions scoped to ≤ 30 lines |
| III. SOLID | ✅ PASS | SRP: each class has one responsibility. OCP: extending `TransactionRead` with `loan_id` is additive. DI: `LoanService` receives repositories via constructor |
| IV. UX Consistency | ✅ PASS | Loans page follows same layout as Accounts page; modal pattern from `TransactionFormModal` reused; all states (loading/empty/error) required |
| V. Testing | ✅ PASS | TDD required — unit tests for `LoanService` written before service; integration tests cover all 9 quickstart scenarios |

### Post-Phase-1 Re-check

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Code Quality | ✅ PASS | `ON DELETE CASCADE` at DB level ensures atomicity without dual-write risk; balance is a single SQL `SUM` expression |
| II. Code Readability | ✅ PASS | `loan_id IS NOT NULL` discriminator explicit in service layer; disbursement vs repayment are distinct named methods |
| III. SOLID | ✅ PASS | `TransactionService.update_transaction` and `delete_transaction` extended via delegation to `LoanService` when `loan_id` set — same open/closed pattern as transfer feature |
| IV. UX Consistency | ✅ PASS | Loan transactions in account list show a visual badge; edit/delete warnings follow existing error display patterns |
| V. Testing | ✅ PASS | 9 integration scenarios in quickstart.md, all verifiable with existing Docker test infrastructure |

No violations. Complexity Tracking table not required.

## Project Structure

### Documentation (this feature)

```text
specs/003-loan-tracking/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/
│   └── api.md           # Phase 1 output
└── tasks.md             # /speckit-tasks output (not yet created)
```

### Source Code (repository root)

```text
backend/
├── alembic/versions/
│   └── 004_add_loans.py                        (new)
└── app/
    ├── models/
    │   ├── loan.py                              (new)
    │   └── transaction.py                       (modified: add loan_id column + relationship)
    ├── repositories/
    │   └── loan_repository.py                   (new)
    ├── schemas/
    │   ├── loan.py                              (new)
    │   └── transaction.py                       (modified: add loan_id to TransactionRead)
    ├── services/
    │   ├── loan_service.py                      (new)
    │   └── transaction_service.py               (modified: loan guard in update/delete)
    └── api/v1/
        ├── loans.py                             (new router)
        └── __init__.py                          (modified: register loans router)

backend/tests/
├── unit/services/
│   └── test_loan_service.py                    (new)
└── integration/
    └── test_loans.py                           (new)

frontend/src/
├── pages/
│   └── LoansPage.tsx                           (new)
├── components/
│   ├── loans/
│   │   ├── LoanCard.tsx                        (new)
│   │   ├── LoanFormModal.tsx                   (new)
│   │   └── LoanDetailModal.tsx                 (new)
│   └── transactions/
│       └── TransactionRow.tsx                  (modified: loan badge when loanId set)
├── services/
│   └── loanService.ts                          (new)
├── hooks/
│   └── useLoans.ts                             (new)
└── types/
    ├── loan.ts                                 (new)
    └── transaction.ts                          (modified: add loanId field)

frontend/src/
├── App.tsx                                     (modified: add /loans route)
└── components/layout/                          (modified: add Loans nav link)
```

**Structure Decision**: Option 2 (existing web application layout). All changes follow the established `backend/app/` and `frontend/src/` conventions. New components go under `frontend/src/components/loans/` mirroring the existing `components/transactions/` pattern.

## Key Implementation Details

### Backend

1. **Migration `004_add_loans.py`**: Creates `loans` table; adds nullable `loan_id` FK (`ON DELETE CASCADE`) to `transactions`; adds indexes on `loans.account_id` and `transactions.loan_id`.

2. **`Loan` SQLAlchemy model** (`backend/app/models/loan.py`): UUID PK, `borrower_name` VARCHAR(255) NOT NULL, `account_id` FK → `accounts.id`, `note` TEXT nullable, timestamps with `onupdate=func.now()`. Relationships: `account`, `transactions`.

3. **`Transaction` model** (`backend/app/models/transaction.py`): Add `loan_id: Mapped[Optional[uuid.UUID]]` column (FK `loans.id` `ondelete="CASCADE"`) and `loan: Mapped[Optional["Loan"]]` relationship.

4. **`LoanRepository`** (`backend/app/repositories/loan_repository.py`): `get_by_id()`, `get_all()`, `create()`, `delete_by_id()`. Getters eagerly load `transactions` (for balance) and `account` (for account name).

5. **`LoanService`** (`backend/app/services/loan_service.py`) — core methods:
   - `create_loan(data: LoanCreate) → LoanRead`: validates account exists, creates `Loan` row + expense `Transaction` with `loan_id` set, returns `LoanRead`.
   - `add_disbursement(loan_id, data: LoanDisbursementCreate) → LoanRead`: validates loan exists, creates expense `Transaction` linked to loan.
   - `add_repayment(loan_id, data: LoanRepaymentCreate) → LoanRead`: validates loan exists, creates income `Transaction` linked to loan.
   - `delete_loan(loan_id) → None`: validates loan exists, deletes `Loan` row (DB cascade removes transactions).
   - `get_loans() → list[LoanRead]`: returns all loans with computed balance.
   - `get_loan_detail(loan_id) → LoanDetailRead`: returns loan + linked transactions ordered by date.

6. **Balance computation** (in `LoanRepository` or mapped by `LoanService`):
   ```python
   outstanding = sum(t.amount for t in loan.transactions if t.type == "expense") \
               - sum(t.amount for t in loan.transactions if t.type == "income")
   ```

7. **`TransactionService` guard**: In `update_transaction` and `delete_transaction`, if `transaction.loan_id is not None`, the `type` and `category_id` fields are silently excluded from the update (same pattern as transfer peer guard).

8. **`TransactionRead` schema**: Add `loan_id: Optional[uuid.UUID] = None`. Add to `extract_from_orm` model validator. `_load_options()` in `TransactionRepository` does not need to load the `loan` relationship since `loan_id` is a plain column.

### Frontend

1. **`/loans` route**: Added to `App.tsx`. Accessible via sidebar/nav link "Loans".

2. **`LoansPage`** (`frontend/src/pages/LoansPage.tsx`): Lists all loans via `useLoans()`. Shows `LoanCard` per loan. "New Loan" FAB opens `LoanFormModal` in create mode. Empty state: "No loans yet."

3. **`LoanCard`** (`frontend/src/components/loans/LoanCard.tsx`): Displays borrower name, account name, outstanding balance (color-coded), creation date. Action buttons: "Add Disbursement", "Record Repayment", "View Transactions", "Delete" (with confirmation dialog).

4. **`LoanFormModal`** (`frontend/src/components/loans/LoanFormModal.tsx`): Three modes — `create` (borrower name + account select + amount + date + note), `disburse` (amount + date + note), `repay` (amount + date + note). Validation inline.

5. **`LoanDetailModal`** (`frontend/src/components/loans/LoanDetailModal.tsx`): Shows list of linked transactions with disbursement/repayment indicator, amount, date. Read-only; user edits via account transaction list.

6. **`TransactionRow` update**: When `transaction.loanId !== null`, show a small "Loan" chip with borrower name resolved from `useLoans()` cache. Clicking chip opens `LoanDetailModal`.

7. **`useLoans` hook** (`frontend/src/hooks/useLoans.ts`): `useLoans()`, `useLoanDetail(id)`, `useCreateLoan()`, `useAddDisbursement(loanId)`, `useAddRepayment(loanId)`, `useDeleteLoan()`. Mutations invalidate `['loans']` and `['accounts']` query keys.

## Complexity Tracking

> No violations. No entries required.
