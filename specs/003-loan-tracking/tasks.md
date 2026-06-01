# Tasks: Loan Tracking

**Input**: Design documents from `specs/003-loan-tracking/`

**Prerequisites**: plan.md ✅ | spec.md ✅ | research.md ✅ | data-model.md ✅ | contracts/api.md ✅ | quickstart.md ✅

**Tests**: Included (TDD required by constitution — tests written before implementation, must fail first)

**Organization**: Tasks grouped by user story for independent delivery and testing.

---

## Phase 1: Setup (Schema & Model Foundation)

**Purpose**: DB migration that every user story depends on. Must complete before any story begins.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [ ] T001 Write Alembic migration `004_add_loans.py` in `backend/alembic/versions/004_add_loans.py`: CREATE TABLE loans (id UUID PK, borrower_name VARCHAR(255) NOT NULL, account_id UUID NOT NULL FK → accounts.id, note TEXT NULL, created_at TIMESTAMP server_default=now(), updated_at TIMESTAMP server_default=now()); ALTER TABLE transactions ADD COLUMN loan_id UUID NULL REFERENCES loans(id) ON DELETE CASCADE; CREATE INDEX idx_loans_account_id ON loans(account_id); CREATE INDEX idx_transactions_loan_id ON transactions(loan_id); write matching downgrade

**Checkpoint**: Run `alembic upgrade head` inside backend container — migration applies cleanly, existing data unaffected.

---

## Phase 2: Foundational (Cross-Story Type Contracts)

**Purpose**: ORM models, repository, Pydantic schemas, TypeScript types — shared by all user stories. Must be stable before any story implementation.

**⚠️ CRITICAL**: Both backend and frontend type contracts must be complete before any story can be tested end-to-end.

- [ ] T002 Create `Loan` SQLAlchemy model in `backend/app/models/loan.py`: UUID PK (`default=uuid.uuid4`), `borrower_name: Mapped[str]` (String(255) NOT NULL), `account_id: Mapped[uuid.UUID]` (FK → accounts.id NOT NULL), `note: Mapped[Optional[str]]` (Text nullable), `created_at/updated_at` with `server_default=func.now()` / `onupdate=func.now()`; relationships: `account: Mapped["Account"]`, `transactions: Mapped[list["Transaction"]]` (back_populates="loan", lazy="select")
- [ ] T003 Update `Transaction` SQLAlchemy model in `backend/app/models/transaction.py`: add `loan_id: Mapped[Optional[uuid.UUID]]` column with `ForeignKey("loans.id", ondelete="CASCADE")` and `loan: Mapped[Optional["Loan"]]` self-referential relationship (back_populates="transactions", lazy="select")
- [ ] T004 Create `LoanRepository` in `backend/app/repositories/loan_repository.py`: `get_by_id(loan_id)` eagerly loads `transactions` (selectinload) and `account` (joinedload); `get_all()` same eager loading; `create(data: dict) → Loan`; `delete_by_id(loan_id) → None`
- [ ] T005 [P] Create Loan Pydantic schemas in `backend/app/schemas/loan.py`: `LoanCreate` (borrower_name str 1-255, account_id UUID, amount Decimal gt=0 2dp, date Date, note Optional[str] max 500); `LoanDisbursementCreate` (amount, date, note); `LoanRepaymentCreate` (amount, date, note); `LoanTransactionRead` (id, account_id, type, amount, date, note, loan_id, created_at, updated_at); `LoanRead` (id, borrower_name, account_id, account_name str, note, outstanding_balance Decimal, transaction_count int, created_at, updated_at) with `model_config = {"from_attributes": True}`; `LoanDetailRead` (extends LoanRead, adds transactions: list[LoanTransactionRead])
- [ ] T006 [P] Update `TransactionRead` Pydantic schema in `backend/app/schemas/transaction.py`: add `loan_id: Optional[uuid.UUID] = None` field; add `"loan_id": data.loan_id` entry in `extract_from_orm` model_validator return dict
- [ ] T007 [P] Create Loan TypeScript types in `frontend/src/types/loan.ts`: `Loan` interface (id, borrowerName, accountId, accountName, note, outstandingBalance, transactionCount, createdAt, updatedAt); `LoanTransaction` interface (id, accountId, type, amount, date, note, loanId, createdAt, updatedAt); `LoanDetail` (extends Loan with transactions: LoanTransaction[]); `CreateLoanRequest` (borrower_name, account_id, amount, date, note?); `LoanDisbursementRequest` (amount, date, note?); `LoanRepaymentRequest` (amount, date, note?)
- [ ] T008 [P] Update `Transaction` TypeScript interface in `frontend/src/types/transaction.ts`: add `loanId: string | null` field

**Checkpoint**: Existing `GET /accounts/{id}/transactions` returns the new `loan_id: null` field without error. Alembic migration applied.

---

## Phase 3: User Story 1 — Create a Loan (Priority: P1) 🎯 MVP

**Goal**: User can create a loan for a named borrower from a selected account. Loan appears on the Loans page. Account balance decreases. Linked transaction visible in account transaction list.

**Independent Test**: Create account "Checking" ($1000). POST `/api/v1/loans` with `borrower_name="Alice"`, amount=$500. Verify loan listed with `outstanding_balance=500.00`. Verify Checking account balance = $500. Verify `GET /accounts/{id}/transactions` shows one expense transaction with `loan_id` set.

### Tests for User Story 1

> **Write these FIRST — confirm they FAIL before writing implementation**

- [ ] T009 [P] [US1] Write unit tests for `LoanService.create_loan` in `backend/tests/unit/services/test_loan_service.py`: test happy path (loan row + expense transaction created, loan_id set on transaction, outstanding_balance equals initial amount), account not found → HTTP 404, zero amount rejected by schema, negative amount rejected by schema, missing borrower_name rejected by schema
- [ ] T010 [P] [US1] Write integration tests `TestCreateLoan` in `backend/tests/integration/test_loans.py`: covers quickstart scenario 1 (create loan → account balance decreases, loan balance = initial amount, transaction linked), scenario 7 (missing borrower_name → 422), scenario 8 (account not found → 404)

### Implementation for User Story 1

- [ ] T011 [US1] Create `LoanService` in `backend/app/services/loan_service.py`: constructor takes `LoanRepository`, `AccountRepository`, `TransactionRepository`; implement `create_loan(data: LoanCreate) → LoanRead` (validates account exists via `account_repo.get_by_id(data.account_id)`, raises HTTP 404 if not found; creates `Loan` row via `loan_repo.create()`; flushes to get PK; creates expense `Transaction` with `loan_id=loan.id`, `account_id=data.account_id`, `amount=data.amount`, `date=data.date`, `note=data.note`, `category_id=None`, `type="expense"`; commits; returns `LoanRead`); implement `get_loans() → list[LoanRead]`; implement `get_loan_detail(loan_id) → LoanDetailRead` (raises HTTP 404 if not found)
- [ ] T012 [US1] Create loans API router in `backend/app/api/v1/loans.py`: `GET /loans` → `list[LoanRead]` (200); `POST /loans` → `LoanRead` (201); `GET /loans/{loan_id}` → `LoanDetailRead` (200); define `get_loan_service()` FastAPI dependency that constructs `LoanService`; register router in the app's router/init file (find existing router registration pattern via `grep -r "include_router" backend/app/`)
- [ ] T013 [P] [US1] Create `loanService.ts` in `frontend/src/services/loanService.ts`: `getLoans(): Promise<Loan[]>` (GET /loans); `getLoanDetail(loanId: string): Promise<LoanDetail>` (GET /loans/{loanId}); `createLoan(data: CreateLoanRequest): Promise<Loan>` (POST /loans)
- [ ] T014 [P] [US1] Create `useLoans` hook in `frontend/src/hooks/useLoans.ts`: `useLoans()` query with key `['loans']`; `useLoanDetail(loanId: string)` query with key `['loans', loanId]`; `useCreateLoan()` mutation (on success invalidates `['loans']` and `['accounts']` query keys)
- [ ] T015 [US1] Create `LoanCard` component in `frontend/src/components/loans/LoanCard.tsx`: props: `loan: Loan`, `onDisburse`, `onRepay`, `onViewTransactions`, `onDelete`; displays `borrowerName`, `accountName`, outstanding balance (color: positive = MUI `warning.main`, zero/negative = `success.main`), `createdAt` date; action buttons render as icon buttons or text buttons (implementations wired in later phases)
- [ ] T016 [US1] Create `LoanFormModal` in `frontend/src/components/loans/LoanFormModal.tsx`: supports `mode: 'create' | 'disburse' | 'repay'`; create mode renders: `borrowerName` TextField (required, 1-255 chars, inline validation), `accountId` Select (fetches accounts via `useAccounts()`, if empty shows "You need at least one account to create a loan" and disables submit), `amount` TextField (positive decimal), `date` DatePicker, `note` TextField (optional); on submit calls `useCreateLoan()`; closes modal on success; shows error Alert on failure
- [ ] T017 [US1] Create `LoansPage` in `frontend/src/pages/LoansPage.tsx`: fetches loans via `useLoans()`; renders grid of `LoanCard`; FAB (`AddIcon`) opens `LoanFormModal` in create mode; empty state when no loans: "No loans yet. Click + to add your first loan."; loading state: MUI Skeleton cards; error state: MUI Alert
- [ ] T018 [US1] Add `/loans` route to `frontend/src/App.tsx` (render `<LoansPage />`); add "Loans" navigation link to the sidebar/nav component (find it via `glob frontend/src/components/layout/**`)

**Checkpoint**: User can open the Loans page, create a loan for a borrower, see it appear on the Loans page with correct balance, and see the account balance decrease on the Accounts page.

---

## Phase 4: User Story 2 — Add Disbursement (Priority: P2)

**Goal**: User can add additional funds to an existing loan. A new expense transaction is created and linked. Loan outstanding balance increases. Account balance decreases.

**Independent Test**: Starting from a loan with outstanding_balance $500, POST to `/api/v1/loans/{id}/disbursements` with amount=$200. Verify outstanding_balance becomes $700. Verify account balance decreases by $200. Verify a new expense transaction with `loan_id` set appears in the account.

### Tests for User Story 2

> **Write these FIRST — confirm they FAIL before writing implementation**

- [ ] T019 [P] [US2] Write unit tests for `LoanService.add_disbursement` in `backend/tests/unit/services/test_loan_service.py`: test happy path (new expense transaction created and linked, outstanding_balance increases by amount), loan not found → HTTP 404, zero amount rejected by schema
- [ ] T020 [P] [US2] Write integration test `TestAddDisbursement` in `backend/tests/integration/test_loans.py`: covers quickstart scenario 2 (add disbursement → loan balance increases, account balance decreases, new linked transaction appears)

### Implementation for User Story 2

- [ ] T021 [US2] Add `add_disbursement(loan_id: UUID, data: LoanDisbursementCreate) → LoanRead` to `LoanService` in `backend/app/services/loan_service.py`: loads loan via `loan_repo.get_by_id(loan_id)`, raises HTTP 404 if not found; creates expense `Transaction` with `loan_id=loan_id`, `account_id=loan.account_id`, `amount=data.amount`, `date=data.date`, `note=data.note`, `category_id=None`, `type="expense"`; commits; returns refreshed `LoanRead`
- [ ] T022 [US2] Add `POST /loans/{loan_id}/disbursements` endpoint (201, response model `LoanRead`) to `backend/app/api/v1/loans.py`
- [ ] T023 [P] [US2] Add `addDisbursement(loanId: string, data: LoanDisbursementRequest): Promise<Loan>` to `frontend/src/services/loanService.ts` (POST /loans/{loanId}/disbursements)
- [ ] T024 [P] [US2] Add `useAddDisbursement(loanId: string)` mutation to `frontend/src/hooks/useLoans.ts` (on success invalidates `['loans']` and `['accounts']`)
- [ ] T025 [US2] Add disburse mode to `LoanFormModal` in `frontend/src/components/loans/LoanFormModal.tsx`: disburse mode renders amount TextField, date DatePicker, note TextField; title shows "Add Disbursement — {borrowerName}"; on submit calls `useAddDisbursement()`; wire "Add Disbursement" button on `LoanCard` to open modal in disburse mode

**Checkpoint**: User can open an existing loan's card, click "Add Disbursement", enter amount/date, submit, and see the loan balance increase and account balance decrease.

---

## Phase 5: User Story 3 — Record a Repayment (Priority: P3)

**Goal**: User can record a repayment against an existing loan. A new income transaction is created and linked. Loan outstanding balance decreases. Account balance increases. Over-repayment allowed (balance may go negative).

**Independent Test**: Starting from a loan with outstanding_balance $700, POST to `/api/v1/loans/{id}/repayments` with amount=$300. Verify outstanding_balance becomes $400. Verify account balance increases by $300.

### Tests for User Story 3

> **Write these FIRST — confirm they FAIL before writing implementation**

- [ ] T026 [P] [US3] Write unit tests for `LoanService.add_repayment` in `backend/tests/unit/services/test_loan_service.py`: test happy path (new income transaction created and linked, outstanding_balance decreases by amount), over-repayment allowed (balance goes negative), loan not found → HTTP 404, zero amount rejected by schema
- [ ] T027 [P] [US3] Write integration test `TestAddRepayment` in `backend/tests/integration/test_loans.py`: covers quickstart scenario 3 (add repayment → loan balance decreases, account balance increases, new linked income transaction appears)

### Implementation for User Story 3

- [ ] T028 [US3] Add `add_repayment(loan_id: UUID, data: LoanRepaymentCreate) → LoanRead` to `LoanService` in `backend/app/services/loan_service.py`: loads loan, raises HTTP 404 if not found; creates income `Transaction` with `loan_id=loan_id`, `account_id=loan.account_id`, `amount=data.amount`, `date=data.date`, `note=data.note`, `category_id=None`, `type="income"`; commits; returns refreshed `LoanRead`
- [ ] T029 [US3] Add `POST /loans/{loan_id}/repayments` endpoint (201, response model `LoanRead`) to `backend/app/api/v1/loans.py`
- [ ] T030 [P] [US3] Add `addRepayment(loanId: string, data: LoanRepaymentRequest): Promise<Loan>` to `frontend/src/services/loanService.ts` (POST /loans/{loanId}/repayments)
- [ ] T031 [P] [US3] Add `useAddRepayment(loanId: string)` mutation to `frontend/src/hooks/useLoans.ts` (on success invalidates `['loans']` and `['accounts']`)
- [ ] T032 [US3] Add repay mode to `LoanFormModal` in `frontend/src/components/loans/LoanFormModal.tsx`: repay mode renders amount TextField, date DatePicker, note TextField; title shows "Record Repayment — {borrowerName}"; on submit calls `useAddRepayment()`; wire "Record Repayment" button on `LoanCard` to open modal in repay mode

**Checkpoint**: User can record a repayment, see the loan balance decrease, and see the account balance increase.

---

## Phase 6: User Story 4 — Transaction Edits Reflect in Loan Balance (Priority: P4)

**Goal**: Editing a linked transaction's amount (via the account transaction list) automatically reflects in the loan's outstanding balance on the Loans page. Loan-linked transactions show a visual indicator in the account transaction list.

**Independent Test**: Given a loan with one $500 disbursement, PATCH that transaction to `amount=600`. Verify `GET /loans/{id}` returns `outstanding_balance=600`. Verify the account transaction list shows a "Loan" badge on the transaction linking to the correct borrower.

### Tests for User Story 4

> **Write these FIRST — confirm they FAIL before writing implementation**

- [ ] T033 [P] [US4] Write unit tests for `TransactionService` loan guard in `backend/tests/unit/services/test_loan_service.py` (append to existing file): updating a loan-linked transaction ignores `type` and `category_id` fields; `type` and `category_id` passed in update payload do not change the stored values
- [ ] T034 [P] [US4] Write integration tests in `backend/tests/integration/test_loans.py`: quickstart scenario 4 (PATCH transaction amount → `GET /loans/{id}` returns updated balance); quickstart scenario 6 (DELETE linked transaction via account endpoint → loan balance recalculates, loan record persists)

### Implementation for User Story 4

- [ ] T035 [US4] Update `TransactionService.update_transaction` in `backend/app/services/transaction_service.py`: after loading transaction, if `transaction.loan_id is not None`, remove `type` and `category_id` keys from the update payload before passing to `repository.update()` (same pattern as transfer peer guard — loan balance recalculation is automatic since it is computed on read)
- [ ] T036 [P] [US4] Create `LoanDetailModal` in `frontend/src/components/loans/LoanDetailModal.tsx`: props `loanId: string`, `open: boolean`, `onClose: () => void`; fetches detail via `useLoanDetail(loanId)`; renders list of `LoanTransaction` items with type icon (ArrowUpwardIcon for expense/disbursement, ArrowDownwardIcon for income/repayment), formatted amount, date, note; loading/empty/error states; wire "View Transactions" button on `LoanCard` to open this modal
- [ ] T037 [P] [US4] Update `TransactionRow` in `frontend/src/components/transactions/TransactionRow.tsx`: when `transaction.loanId !== null`, resolve borrower name from `useLoans()` cache by matching `loan.id === transaction.loanId`; render a small MUI `Chip` labeled "Loan: {borrowerName}" (or "Loan (deleted)" if loan not found in cache) next to the transaction type indicator; clicking the chip opens `LoanDetailModal` for that loan

**Checkpoint**: Editing a transaction from the account view updates the loan balance automatically. Loan transactions show a badge in the account transaction list.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Delete loan feature, remaining integration scenarios, edge case handling.

- [ ] T038 [P] Write integration test `TestDeleteLoan` in `backend/tests/integration/test_loans.py`: quickstart scenario 5 (DELETE /loans/{id} → loan removed, all linked transactions removed, account balance fully restored)
- [ ] T039 [P] Write integration test `TestDeleteLinkedTransaction` in `backend/tests/integration/test_loans.py`: quickstart scenario 6 (DELETE linked transaction via `/accounts/{id}/transactions/{tx_id}` → loan record persists, loan balance recalculates, loan transaction_count decreases)
- [ ] T040 [P] Add `delete_loan(loan_id: UUID) → None` to `LoanService` in `backend/app/services/loan_service.py`: loads loan via `loan_repo.get_by_id(loan_id)`, raises HTTP 404 if not found; calls `loan_repo.delete_by_id(loan_id)` (DB `ON DELETE CASCADE` handles transaction cleanup atomically)
- [ ] T041 [P] Add `DELETE /loans/{loan_id}` endpoint (204 No Content) to `backend/app/api/v1/loans.py`
- [ ] T042 [P] Add `deleteLoan(loanId: string): Promise<void>` to `frontend/src/services/loanService.ts` (DELETE /loans/{loanId})
- [ ] T043 [P] Add `useDeleteLoan()` mutation to `frontend/src/hooks/useLoans.ts` (on success invalidates `['loans']` and `['accounts']`)
- [ ] T044 Add "Delete" action to `LoanCard` in `frontend/src/components/loans/LoanCard.tsx`: renders a `Button` or `IconButton` with `DeleteIcon`; clicking shows MUI `Dialog` confirmation with warning "This will permanently delete the loan and all {transactionCount} linked transactions. Account balances will be restored."; on confirm calls `useDeleteLoan()`; closes modal on success; shows error Alert on failure

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 — BLOCKS all user stories
- **US1 (Phase 3)**: Depends on Phase 2 — no dependency on US2/US3/US4
- **US2 (Phase 4)**: Depends on Phase 2 — requires US1 complete (disburse mode added to LoanFormModal from US1)
- **US3 (Phase 5)**: Depends on Phase 2 — requires US1 complete (repay mode added to LoanFormModal from US1)
- **US4 (Phase 6)**: Depends on Phase 2 — requires US1 complete (LoanCard wires view-transactions action; TransactionRow depends on useLoans() from US1)
- **Polish (Phase 7)**: Depends on all story phases

### User Story Dependencies

- **US1**: Can start after Foundational — no story dependencies (MVP)
- **US2**: Requires US1 (LoanFormModal in disburse mode extends create modal; useAddDisbursement hook is additive)
- **US3**: Requires US1 (same reason as US2)
- **US4**: Requires US1 (LoanDetailModal uses useLoanDetail which is set up in US1; TransactionRow uses useLoans from US1)

### Within Each User Story

- Tests MUST be written and FAIL before implementation tasks begin
- Models/schemas before service before endpoint (backend)
- Service hook before component update (frontend)
- Backend and frontend tasks within a story marked [P] can run in parallel (different files, no conflict)

### Parallel Opportunities Per Story

```
US1 parallel (different files, no conflict):
  T009 unit tests  ||  T010 integration tests
  T013 loanService.ts  ||  T014 useLoans.ts

US2 parallel (different files, no conflict):
  T019 unit tests  ||  T020 integration tests
  T023 loanService.ts  ||  T024 useLoans.ts

US3 parallel (different files, no conflict):
  T026 unit tests  ||  T027 integration tests
  T030 loanService.ts  ||  T031 useLoans.ts

US4 parallel (different files, no conflict):
  T033 unit tests  ||  T034 integration tests
  T036 LoanDetailModal  ||  T037 TransactionRow

Polish parallel:
  T038 integration tests  ||  T039 integration tests
  T040 LoanService.delete_loan  ||  T041 DELETE endpoint  ||  T042 frontend service  ||  T043 hook
```

---

## Implementation Strategy

### MVP (User Story 1 Only)

1. Complete Phase 1: Setup (T001)
2. Complete Phase 2: Foundational (T002–T008)
3. Complete Phase 3: User Story 1 (T009–T018)
4. **STOP and VALIDATE**: Verify quickstart scenario 1 end-to-end
5. Demo: loans page shows created loan with correct balance; account balance decreased

### Incremental Delivery

1. Setup + Foundational → migration applied, types updated
2. US1 complete → loans can be created, viewed (**MVP**)
3. US2 complete → disbursements can be added
4. US3 complete → repayments can be recorded
5. US4 complete → balance auto-updates on transaction edits; loan badge in account view
6. Polish → delete loan + all quickstart scenarios validated

---

## Notes

- `[P]` = parallelizable with other `[P]` tasks in same phase (different files, no dependency)
- `[US1/2/3/4]` maps task to user story for traceability
- Balance is always computed: `SUM(expense amounts) - SUM(income amounts)` over linked transactions — never stored
- `loan_id IS NOT NULL` is the loan discriminator on transactions (analogous to `transfer_peer_id IS NOT NULL`)
- Loan-linked transactions have `category_id=None` and `transfer_peer_id=None` (mutually exclusive with transfer legs)
- `ON DELETE CASCADE` on `transactions.loan_id → loans.id` ensures atomic loan deletion at the DB layer
