# Tasks: Account Transfers

**Input**: Design documents from `specs/002-account-transfers/`

**Prerequisites**: plan.md ✅ | spec.md ✅ | research.md ✅ | data-model.md ✅ | contracts/api.md ✅ | quickstart.md ✅

**Tests**: Included (TDD required by constitution — tests written before implementation, must fail first)

**Organization**: Tasks grouped by user story for independent delivery and testing.

---

## Phase 1: Setup (Schema & Model Foundation)

**Purpose**: DB migration and ORM model changes that every user story depends on. Must complete before any story begins.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [X] T001 Write Alembic migration `003_add_transfer_peer.py` in `backend/alembic/versions/003_add_transfer_peer.py`: make `category_id` nullable, add `transfer_peer_id UUID NULLABLE FK → transactions.id ON DELETE SET NULL`, add partial index `idx_transactions_transfer_peer`
- [X] T002 Update `Transaction` SQLAlchemy model in `backend/app/models/transaction.py`: add `transfer_peer_id: Mapped[Optional[uuid.UUID]]` column and `transfer_peer: Mapped[Optional["Transaction"]]` self-referential relationship (`lazy="select"`); mark `category_id` as `nullable=True`
- [X] T003 Update `TransactionRepository` in `backend/app/repositories/transaction_repository.py`: extend `_category_options()` to also selectinload `transaction.transfer_peer` relationship; add `delete_by_id(entity_id)` method that deletes a row by PK

**Checkpoint**: Run `alembic upgrade head` inside backend container — migration applies cleanly, existing data unaffected.

---

## Phase 2: Foundational (Cross-Story Schema Contracts)

**Purpose**: Schema updates shared by all three user stories. Must be stable before story implementation.

**⚠️ CRITICAL**: Both backend and frontend type contracts must be updated before any story can be tested end-to-end.

- [X] T004 Update `TransactionRead` Pydantic schema in `backend/app/schemas/transaction.py`: change `category: CategoryRead` → `category: Optional[CategoryRead]`; add `transfer_peer_id: Optional[uuid.UUID]`; add `transfer_peer_account_id: Optional[uuid.UUID]`; add `model_validator` that derives `transfer_peer_account_id` from the loaded ORM relationship (set to `transfer_peer.account_id` when `transfer_peer_id` is not None)
- [X] T005 Update `Transaction` TypeScript interface in `frontend/src/types/transaction.ts`: change `category: Category | null` (was non-nullable); add `transferPeerId: string | null`; add `transferPeerAccountId: string | null`

**Checkpoint**: Existing `GET /accounts/{id}/transactions` for a regular income/expense transaction returns the new `transfer_peer_id: null` and `transfer_peer_account_id: null` fields without error.

---

## Phase 3: User Story 1 — Create a Transfer (Priority: P1) 🎯 MVP

**Goal**: User can create a transfer between two accounts. Two linked transaction rows are created atomically. Both account balances update correctly.

**Independent Test**: Create Account A (balance $1000) and Account B (balance $200). POST to `/api/v1/accounts/{A}/transfers` with `amount=300`. Verify Account A balance = $700, Account B balance = $500, each account's transaction list has one transfer leg with `transfer_peer_id` pointing to the other.

### Tests for User Story 1

> **Write these FIRST — confirm they FAIL before writing implementation**

- [X] T006 [P] [US1] Write unit tests for `TransferService.create_transfer` in `backend/tests/unit/services/test_transfer_service.py`: test happy path (two rows created with correct types/amounts/peer IDs), self-transfer rejected (HTTP 422), destination not found (HTTP 404), source not found (HTTP 404), zero/negative amount rejected by schema
- [X] T007 [P] [US1] Write integration test `test_create_transfer` in `backend/tests/integration/test_transfers.py`: covers quickstart scenario 1 (balances correct after transfer), scenario 4 (self-transfer → 422), scenario 5 (missing destination → 404); use `run_integration_tests.sh` DB setup

### Implementation for User Story 1

- [X] T008 [P] [US1] Add `TransferCreate` Pydantic schema in `backend/app/schemas/transaction.py`: fields `destination_account_id: UUID`, `amount: Decimal (gt=0, 2dp)`, `date: date`, `note: Optional[str] (max 500)`; add `TransferRead` schema (same shape as `TransactionRead` minus `category`; confirm `transfer_peer_id` and `transfer_peer_account_id` are required non-null)
- [X] T009 [US1] Create `TransferService` class in `backend/app/services/transfer_service.py`: constructor takes `TransactionRepository` and `AccountRepository`; implement `create_transfer(source_account_id, data: TransferCreate) → TransferRead` — validates both accounts exist and differ, creates expense leg + income leg in single `session.begin()` block, flushes to get PKs, sets `transfer_peer_id` on both, returns source leg as `TransactionRead` (depends on T006 tests failing, T008 schema)
- [X] T010 [US1] Add `POST /accounts/{account_id}/transfers` endpoint in `backend/app/api/v1/transactions.py`: define `get_transfer_service()` dependency that constructs `TransferService`; route calls `service.create_transfer()`; response model `TransactionRead`; status `201` (depends on T009)
- [X] T011 [P] [US1] Add `createTransfer(accountId: string, data: CreateTransferRequest): Promise<Transaction>` to `frontend/src/services/transactionService.ts`: POST to `/accounts/{accountId}/transfers`; add `CreateTransferRequest` interface to `frontend/src/types/transaction.ts`
- [X] T012 [P] [US1] Add `useCreateTransfer(accountId: string)` mutation hook in `frontend/src/hooks/useTransactions.ts`: calls `createTransfer()`; on success invalidates `['transactions', accountId]` and `['accounts']` query keys (so both account balances refresh)
- [X] T013 [US1] Update `TransactionFormModal` in `frontend/src/components/transactions/TransactionFormModal.tsx`: add "Transfer" as third `ToggleButton` value; when `type === 'transfer'`, hide `CategoryTreeSelect` and show a destination account `Select` (fetches accounts via `useAccounts()`, filters out current `accountId`); on submit call `createTransfer()` instead of `createTransaction()`; show error if fewer than 2 accounts are available (depends on T012)
- [X] T014 [US1] Update `TransactionRow` in `frontend/src/components/transactions/TransactionRow.tsx`: when `transaction.transferPeerId !== null`, render `SwapHorizIcon` instead of income/expense arrow; replace category chip with a chip showing "Transfer → {peer account name}" (resolve name from `useAccounts()` cache using `transaction.transferPeerAccountId`); hide note section if note is null (already done, verify) (depends on T013 — visual only, independent of modal logic)

**Checkpoint**: User can open transfer modal, pick destination, submit, and see both account balances update on the accounts page. Transfer rows show the linked account name in each transaction list.

---

## Phase 4: User Story 2 — Edit a Transfer (Priority: P2)

**Goal**: User can edit amount, date, or note on a transfer leg. Both linked legs update atomically. Balances recalculate.

**Independent Test**: Create a transfer of $300 between A and B. PATCH the source leg with `amount=400`. Verify both legs show $400. Verify Account A balance = $600 and Account B balance = $600.

### Tests for User Story 2

> **Write these FIRST — confirm they FAIL before writing implementation**

- [X] T015 [P] [US2] Write unit tests for `TransferService.update_transfer` in `backend/tests/unit/services/test_transfer_service.py`: test amount sync (both legs updated), date sync, note sync, that `type`/`category_id` fields in payload are ignored for transfer legs
- [X] T016 [P] [US2] Write integration test `test_update_transfer` in `backend/tests/integration/test_transfers.py`: covers quickstart scenario 2 (PATCH source leg, verify destination leg amount changes and both balances update)

### Implementation for User Story 2

- [X] T017 [P] [US2] Add `TransferUpdate` Pydantic schema in `backend/app/schemas/transaction.py`: fields `amount: Optional[Decimal]`, `date: Optional[date]`, `note: Optional[str]`; no `type` or `category_id` fields
- [X] T018 [US2] Add `update_transfer(account_id, transaction_id, data: TransferUpdate) → TransactionRead` to `TransferService` in `backend/app/services/transfer_service.py`: loads transaction, verifies it belongs to `account_id` and has a peer, updates both legs with same amount/date/note inside `session.begin()` (depends on T015 tests failing, T017 schema)
- [X] T019 [US2] Update `TransactionService.update_transaction` in `backend/app/services/transaction_service.py`: after loading transaction, if `transaction.transfer_peer_id` is not None, delegate to `TransferService.update_transfer()` instead of the regular update path; inject `TransferService` via constructor or instantiate from shared repositories (depends on T018)
- [X] T020 [US2] Update edit mode in `TransactionFormModal` in `frontend/src/components/transactions/TransactionFormModal.tsx`: when `mode === 'edit'` and `transaction.transferPeerId !== null`, show "Transfer" toggle as selected (disabled/read-only), hide category selector, show read-only destination account label (`transferPeerAccountId` → account name), allow editing only `amount`, `date`, `note` (depends on T013 — extends existing edit mode logic)

**Checkpoint**: Opening an existing transfer transaction in the edit modal shows read-only transfer type and destination. Saving amount/date/note changes both legs and refreshes balances.

---

## Phase 5: User Story 3 — Delete a Transfer (Priority: P3)

**Goal**: User can delete a transfer from either account's transaction list. Both legs are deleted atomically. Balances are fully restored.

**Independent Test**: Create a transfer of $300 between A and B. DELETE the destination leg. Verify both transaction lists are empty and both account balances return to their initial values.

### Tests for User Story 3

> **Write these FIRST — confirm they FAIL before writing implementation**

- [X] T021 [P] [US3] Write unit tests for `TransferService.delete_transfer` in `backend/tests/unit/services/test_transfer_service.py`: test both legs deleted, non-transfer transaction returns 404 (handled by regular delete), transaction not belonging to account returns 404
- [X] T022 [P] [US3] Write integration test `test_delete_transfer` in `backend/tests/integration/test_transfers.py`: covers quickstart scenario 3 (delete from destination side, verify source also gone, verify balances restored)

### Implementation for User Story 3

- [X] T023 [US3] Add `delete_transfer(account_id, transaction_id) → None` to `TransferService` in `backend/app/services/transfer_service.py`: loads transaction + peer, verifies ownership, deletes both inside `session.begin()` using `delete_by_id()` from T003 (depends on T021 tests failing, T003)
- [X] T024 [US3] Add `delete_transaction(account_id, transaction_id) → None` to `TransactionService` in `backend/app/services/transaction_service.py`: if transaction has `transfer_peer_id`, delegate to `TransferService.delete_transfer()`; otherwise call `repository.delete_by_id()` directly (depends on T023)
- [X] T025 [US3] Add `DELETE /accounts/{account_id}/transactions/{transaction_id}` endpoint in `backend/app/api/v1/transactions.py`: calls `service.delete_transaction()`; response `204 No Content` (depends on T024)
- [X] T026 [P] [US3] Add `deleteTransaction(accountId: string, transactionId: string): Promise<void>` to `frontend/src/services/transactionService.ts`: DELETE to `/accounts/{accountId}/transactions/{transactionId}`
- [X] T027 [P] [US3] Add `useDeleteTransaction(accountId: string)` mutation hook in `frontend/src/hooks/useTransactions.ts`: calls `deleteTransaction()`; on success invalidates `['transactions', accountId]` and `['accounts']` query keys
- [X] T028 [US3] Add delete action to `TransactionFormModal` in `frontend/src/components/transactions/TransactionFormModal.tsx`: in `mode === 'edit'`, add a "Delete" button (MUI `Button` color="error"); clicking shows an inline confirmation (`Dialog` or simple confirm state); on confirm calls `deleteTransaction()` via `useDeleteTransaction()` and closes modal (depends on T027)

**Checkpoint**: Opening a transfer transaction and clicking Delete removes both legs. Both account balances restore. Same behaviour when triggered from either account's transaction list.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Edge case handling, UX consistency, and final validation.

- [X] T029 [P] Handle deleted-peer-account edge case in `frontend/src/components/transactions/TransactionRow.tsx`: if `transferPeerAccountId` is set but no account with that ID exists in the accounts cache, display "Transfer (deleted account)" label gracefully instead of empty/null
- [X] T030 [P] Add frontend validation in `TransactionFormModal` when Transfer selected but fewer than 2 accounts exist: show inline message "You need at least two accounts to create a transfer" and disable the submit button; accounts list already in cache from `useAccounts()`
- [X] T031 Run all six quickstart.md integration scenarios via the Docker integration test script (`backend/scripts/run_integration_tests.sh`) and confirm all pass; fix any failures before marking complete

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 completion — BLOCKS all user stories
- **US1 (Phase 3)**: Depends on Phase 2 — no dependency on US2 or US3
- **US2 (Phase 4)**: Depends on Phase 2 — requires US1 complete (edit form extends create modal)
- **US3 (Phase 5)**: Depends on Phase 2 — requires US1 complete (delete action lives in edit modal from T028)
- **Polish (Phase 6)**: Depends on all story phases

### User Story Dependencies

- **US1**: Can start after Foundational — no story dependencies
- **US2**: Requires US1 complete (edit modal and service build on create infrastructure)
- **US3**: Requires US1 complete (delete modal action added to edit modal from US1); US2 completion optional but recommended

### Within Each User Story

- Tests MUST be written and FAIL before implementation tasks begin
- Schemas before service before endpoint (backend)
- Service hook before modal update (frontend)
- Backend and frontend tasks within a story marked [P] can run in parallel (different files)

### Parallel Opportunities Per Story

```
US1 parallel (different files, no conflict):
  T006 unit tests  ||  T007 integration tests
  T008 schema      ||  T011 frontend service  ||  T012 frontend hook

US2 parallel (different files, no conflict):
  T015 unit tests  ||  T016 integration tests
  T017 schema      (then T018, T019, T020 sequential)

US3 parallel (different files, no conflict):
  T021 unit tests  ||  T022 integration tests
  T026 frontend service  ||  T027 frontend hook
```

---

## Implementation Strategy

### MVP (User Story 1 Only)

1. Complete Phase 1: Setup (T001–T003)
2. Complete Phase 2: Foundational (T004–T005)
3. Complete Phase 3: User Story 1 (T006–T014)
4. **STOP and VALIDATE**: Verify quickstart scenario 1 end-to-end
5. Demo: accounts page shows correct balances after transfer; transfer row shows linked account name

### Incremental Delivery

1. Setup + Foundational → migration applied, types updated
2. US1 complete → transfers can be created, displayed (**MVP**)
3. US2 complete → transfers can be edited
4. US3 complete → transfers can be deleted
5. Polish → edge cases handled, all quickstart scenarios pass

---

## Notes

- `[P]` = parallelizable with other `[P]` tasks in same phase (different files, no dependency)
- `[US1/2/3]` maps task to user story for traceability
- Run `docker compose up --build` after each phase to verify backend + frontend together
- Constitution requires TDD: write tests, run them (expect failure), then implement
- Transfer legs are stored as `type=expense` (source) and `type=income` (destination) — balance formula unchanged; `transfer_peer_id IS NOT NULL` is the transfer discriminator
