---
description: "Task list for Personal Expense & Account Manager"
---

# Tasks: Personal Expense & Account Manager

**Input**: Design documents from `specs/001-expense-account-manager/`

**Prerequisites**: plan.md ✅ | spec.md ✅ | research.md ✅ | data-model.md ✅ | contracts/ ✅

**Tests**: TDD required per constitution — test tasks appear before their implementation counterparts
within each phase. Backend unit tests use mocked repositories (no DB). Integration tests run via
`backend/scripts/run_integration_tests.sh` only.

**Organization**: Tasks grouped by user story for independent implementation and testing.

---

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: User story label (US1, US2, US3)
- All tasks include exact file paths

---

## Phase 1: Setup (Project Skeleton)

**Purpose**: Create directory structure, initialize package manifests, Docker config, and env files.
No implementation logic in this phase.

- [x] T001 Create `backend/` directory tree per plan.md (`app/api/v1/`, `app/core/`, `app/models/`, `app/schemas/`, `app/services/`, `app/repositories/`, `alembic/versions/`, `tests/unit/`, `tests/integration/`, `scripts/`)
- [x] T002 [P] Create `frontend/` directory tree per plan.md (`src/components/layout/`, `src/components/accounts/`, `src/components/transactions/`, `src/components/common/`, `src/pages/`, `src/services/`, `src/hooks/`, `src/types/`, `src/theme/`, `src/__tests__/components/`, `src/__tests__/pages/`)
- [x] T003 Create `backend/pyproject.toml` with dependencies: `fastapi`, `sqlalchemy[asyncio]>=2.0`, `asyncpg`, `alembic`, `pydantic>=2`, `pydantic-settings`, `uvicorn[standard]`; dev/test deps: `pytest`, `pytest-asyncio`, `httpx`, `pytest-cov`; pytest config: `addopts = "-m not integration"`, markers `unit` and `integration`
- [x] T004 [P] Create `frontend/package.json` with dependencies: `react@^18`, `react-dom@^18`, `react-router-dom@^6`, `@mui/material@^6`, `@mui/icons-material@^6`, `@emotion/react`, `@emotion/styled`, `@tanstack/react-query@^5`, `axios`; devDeps: `vite@^5`, `typescript@^5`, `vitest`, `@testing-library/react`, `@testing-library/user-event`, `msw`, `@vitejs/plugin-react`
- [x] T005 [P] Create `frontend/vite.config.ts` with `@vitejs/plugin-react`, server proxy `'/api' → 'http://backend:8000'` (Docker) and `'http://localhost:8000'` (local), Vitest `environment: 'jsdom'` config
- [x] T006 [P] Create `frontend/tsconfig.json` with `strict: true`, `jsx: react-jsx`, path aliases
- [x] T007 Create `backend/Dockerfile` using `python:3.12-slim`; install deps from `pyproject.toml` via pip; CMD `uvicorn app.main:app --host 0.0.0.0 --port 8000`
- [x] T008 [P] Create `frontend/Dockerfile` multi-stage: stage 1 `node:20-alpine` builds `npm run build`; stage 2 `nginx:alpine` serves `/dist`
- [x] T009 Create `docker-compose.yml` with three services: `db` (postgres:16-alpine, env vars from `.env`, healthcheck `pg_isready`), `backend` (build `./backend`, `depends_on: db: condition: service_healthy`, port 8000), `frontend` (build `./frontend`, depends on `backend`, port 5173/80)
- [x] T010 [P] Create `.env.example` with all required variables: `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST=db`, `POSTGRES_PORT=5432`, `DATABASE_URL`, `ALLOWED_ORIGINS=http://localhost:5173`, `VITE_API_BASE_URL=http://localhost:8000/api/v1`

**Checkpoint**: All configuration files exist. `docker compose build` succeeds (no app code yet).

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared backend infrastructure and frontend shell that ALL user stories depend on.
No user story work begins until this phase is complete.

**⚠️ CRITICAL**: User story phases are blocked until Phase 2 is fully complete.

- [x] T011 Create `backend/app/core/config.py` — `Settings` class using `pydantic-settings` reading `DATABASE_URL` and `ALLOWED_ORIGINS` from environment; expose singleton `get_settings()` function
- [x] T012 [P] Create `backend/app/core/database.py` — async `create_engine` with `asyncpg`, `AsyncSessionLocal` factory, `get_db` async generator dependency for FastAPI injection
- [x] T013 Create `backend/alembic.ini` and `backend/alembic/env.py` — configure async Alembic runner targeting `DATABASE_URL` from settings; import all models for autogenerate detection
- [x] T014 Create `backend/alembic/versions/001_initial_schema.py` — DDL migration per `data-model.md`: `categories` table (id UUID PK, name, color, parent_id self-FK, sort_order), `accounts` table (id UUID PK, name, initial_balance NUMERIC(15,2), created_at), `transactions` table (id UUID PK, account_id FK, category_id FK, type CHECK, amount CHECK > 0, date, note, created_at, updated_at); indexes on `(account_id, date DESC)` and `(category_id)`
- [x] T015 Create `backend/alembic/versions/002_seed_categories.py` — data migration inserting all 12 root categories with hex colors and all sub-categories per `data-model.md` category tree
- [x] T016 Create `backend/app/models/category.py` — SQLAlchemy `Category` ORM model with `id`, `name`, `color`, `parent_id` self-referential FK, `sort_order`, and `children` relationship
- [x] T017 [P] Create `backend/app/models/account.py` — SQLAlchemy `Account` ORM model with `id`, `name`, `initial_balance`, `created_at`, and `transactions` relationship
- [x] T018 [P] Create `backend/app/models/transaction.py` — SQLAlchemy `Transaction` ORM model with `id`, `account_id` FK, `category_id` FK, `type` (Python `Enum` 'income'/'expense'), `amount`, `date`, `note`, `created_at`, `updated_at`; `updated_at` auto-updates on row modification
- [x] T019 Create `backend/app/repositories/base_repository.py` — abstract `BaseRepository[T]` generic class defining interface: `get_by_id`, `get_all`, `create`, `update`; services depend on this abstraction (DIP)
- [x] T020 [P] Create `backend/app/schemas/account.py` — Pydantic v2 `AccountCreate` (name, optional initial_balance), `AccountRead` (all fields + computed `current_balance: Decimal`)
- [x] T021 [P] Create `backend/app/schemas/transaction.py` — `TransactionCreate` (type, amount validator > 0, date, category_id, optional note), `TransactionUpdate` (all fields optional), `TransactionRead` (all fields + embedded `CategoryRead`)
- [x] T022 [P] Create `backend/app/schemas/category.py` — `CategoryRead` (id, name, color, parent_id, sort_order, children: list[CategoryRead]) with model_rebuild for recursive reference
- [x] T023 Create `backend/app/main.py` — FastAPI app factory: instantiate `FastAPI`, add `CORSMiddleware` reading allowed origins from settings, mount `api_v1_router` at `/api/v1`, add `/health` endpoint returning `{"status": "ok"}`
- [x] T024 Create `backend/app/api/v1/router.py` — `APIRouter` that includes accounts, transactions, and categories sub-routers with correct prefixes and tags
- [x] T025 Create `backend/scripts/run_integration_tests.sh` — script: (1) `docker run -d --name expense_test_db` postgres:16-alpine with test env vars on port 5433, (2) wait loop `until pg_isready -h localhost -p 5433`, (3) export `TEST_DATABASE_URL` pointing to port 5433, (4) `alembic upgrade head`, (5) `pytest tests/integration/ -v -m integration`, (6) capture exit code, (7) `docker stop && docker rm expense_test_db`, (8) `exit $EXIT_CODE`
- [x] T026 [P] Create `backend/scripts/run_integration_tests.ps1` — PowerShell equivalent of T025: same Docker startup, health wait via `docker exec`, alembic migration, pytest run, teardown, exit code propagation
- [x] T027 Create `backend/tests/conftest.py` — shared fixtures: `mock_account_repo` (MagicMock of AccountRepository), `mock_transaction_repo`, `mock_category_repo` for unit tests; `async_test_client` (httpx `AsyncClient` with app) and `db_session` (AsyncSession against test DB) for integration tests; marks `unit` and `integration`
- [x] T028 [P] Create `frontend/src/theme/theme.ts` — `createTheme` with primary palette `#1976D2`, typography `Roboto`, spacing 8px base; export as default `theme`
- [x] T029 [P] Create `frontend/src/types/account.ts` — `Account` interface (id, name, initialBalance, currentBalance, createdAt), `CreateAccountRequest` (name, initialBalance?)
- [x] T030 [P] Create `frontend/src/types/transaction.ts` — `TransactionType = 'income' | 'expense'`; `Transaction` interface (id, accountId, type, amount, date, note?, category, createdAt, updatedAt); `CreateTransactionRequest`; `UpdateTransactionRequest` (all fields optional)
- [x] T031 [P] Create `frontend/src/types/category.ts` — `Category` interface (id, name, color, parentId, sortOrder, children: Category[])
- [x] T032 Create `frontend/src/App.tsx` — `QueryClientProvider` wrapping `ThemeProvider` wrapping `BrowserRouter`; routes: `/` → `AccountsPage`, `/accounts/:accountId` → `TransactionsPage`; `CssBaseline` applied
- [x] T033 [P] Create `frontend/src/components/layout/NavBar.tsx` — MUI `AppBar` + `Toolbar`; home `IconButton` navigates to `/`; `Typography` title "Expense Manager"; right-side slot left intentionally empty for future nav links (use `Box sx={{ flexGrow: 1 }}` spacer)
- [x] T034 [P] Create `frontend/src/components/layout/Layout.tsx` — wrapper rendering `NavBar` + `Container` child content; `maxWidth="lg"`
- [x] T035 [P] Create `frontend/src/services/apiClient.ts` — axios instance with `baseURL: import.meta.env.VITE_API_BASE_URL`; response interceptor that throws normalized `ApiError` with `message` field
- [x] T036 [P] Create `frontend/src/components/common/EmptyState.tsx` — MUI `Box` centered; accepts `icon: ReactNode`, `title: string`, `subtitle?: string` props; used for empty accounts and empty transactions states
- [x] T037 [P] Create `frontend/src/components/common/LoadingSpinner.tsx` — `Box` with `display: flex`, `justifyContent: center`, `alignItems: center`, `minHeight: 200`; renders MUI `CircularProgress`
- [x] T038 [P] Create `frontend/src/components/common/ErrorAlert.tsx` — MUI `Alert severity="error"` accepting `message: string` prop; displayed inline in page content

**Checkpoint**: Backend starts (`uvicorn`), `GET /api/v1/categories` returns 12 root categories.
Frontend shell renders NavBar + routing. Docker Compose `up` brings all services online.

---

## Phase 3: User Story 1 — Manage Accounts (Priority: P1) 🎯 MVP

**Goal**: User can create accounts with an initial balance and see them as cards on the home page
with live computed balances.

**Independent Test**: Open app → empty state shown → create account "Checking, $1500" → card
appears with balance $1500 → add $200 income transaction → balance shows $1700.

### Tests for User Story 1 (TDD — write and confirm failing BEFORE implementation)

- [x] T039 [P] [US1] Write unit tests for `AccountService` in `backend/tests/unit/test_account_service.py` — test `list_accounts_returns_all_with_balance`, `create_account_returns_created_with_zero_balance`, `get_account_by_id_raises_404_when_not_found` using `mock_account_repo` fixture
- [x] T040 [P] [US1] Write integration tests for accounts API in `backend/tests/integration/test_accounts_api.py` — test `GET /api/v1/accounts` returns empty list, `POST /api/v1/accounts` creates and returns account with `current_balance == initial_balance`, `GET /api/v1/accounts/{id}` returns 404 for unknown id
- [x] T041 [P] [US1] Write frontend component tests in `frontend/src/__tests__/components/AccountCard.test.tsx` — test card renders account name and formatted balance; test negative balance displayed in red; use MSW to mock API
- [x] T042 [P] [US1] Write frontend page test in `frontend/src/__tests__/pages/AccountsPage.test.tsx` — test empty state shown when no accounts; test account cards render after mock API returns accounts; test "Create Account" dialog opens on button click

### Implementation for User Story 1

- [x] T043 [US1] Create `backend/app/repositories/account_repository.py` — `AccountRepository` extends `BaseRepository[Account]`; implement `get_all_with_balance` (LEFT JOIN + SUM aggregate per `data-model.md` balance formula), `create`, `get_by_id` (raise `HTTPException 404` if not found)
- [x] T044 [US1] Create `backend/app/services/account_service.py` — `AccountService` receives `AccountRepository` via constructor injection; methods `list_accounts() -> list[AccountRead]`, `create_account(data: AccountCreate) -> AccountRead`, `get_account(id: UUID) -> AccountRead`; no DB logic here (delegated to repository)
- [x] T045 [US1] Create `backend/app/api/v1/accounts.py` — `APIRouter` with `GET /accounts` → `list_accounts`, `POST /accounts` → `create_account` (status 201), `GET /accounts/{account_id}` → `get_account`; inject `AccountService` via FastAPI `Depends`
- [x] T046 [US1] Create `frontend/src/services/accountService.ts` — functions: `getAccounts(): Promise<Account[]>`, `createAccount(data: CreateAccountRequest): Promise<Account>`, `getAccount(id: string): Promise<Account>`; all use `apiClient`
- [x] T047 [US1] Create `frontend/src/hooks/useAccounts.ts` — `useAccounts()` hook with `useQuery(['accounts'], getAccounts)`; `useCreateAccount()` mutation with `onSuccess` invalidating `['accounts']` query cache
- [x] T048 [US1] Create `frontend/src/components/accounts/AccountCard.tsx` — MUI `Card` displaying account `name` (Typography h6), `currentBalance` formatted as currency (Typography body1, red if negative), `createdAt`; entire card is `CardActionArea` navigating to `/accounts/:id` on click
- [x] T049 [US1] Create `frontend/src/components/accounts/CreateAccountDialog.tsx` — MUI `Dialog` with form: `name` TextField (required, 1–100 chars), `initialBalance` TextField (number, default 0); submit calls `useCreateAccount` mutation; shows inline validation errors; closes on success or cancel
- [x] T050 [US1] Create `frontend/src/components/accounts/AccountList.tsx` — renders `LoadingSpinner` while loading; `ErrorAlert` on error; `EmptyState` (with AddCircle icon, "No accounts yet", "Create your first account") when empty; MUI `Grid` of `AccountCard`s when populated; MUI `Fab` or `Button` "Add Account" opens `CreateAccountDialog`
- [x] T051 [US1] Create `frontend/src/pages/AccountsPage.tsx` — renders `Layout` wrapping `AccountList`; page title "My Accounts" in `Typography h4`

**Checkpoint**: Full US1 independently functional. Home page shows account cards with live balances.
All US1 tests pass.

---

## Phase 4: User Story 2 — View & Add Transactions (Priority: P2)

**Goal**: User clicks an account card, lands on the transaction list, taps the floating button,
fills the modal form (with nested category tree), and the new transaction appears in the list with
the updated account balance.

**Independent Test**: Navigate to an account → empty state shown → add income "$2000, Salary" via
modal → transaction appears in list → navigate back → account balance is updated.

### Tests for User Story 2 (TDD — write and confirm failing BEFORE implementation)

- [x] T052 [P] [US2] Write unit tests for `TransactionService.create_transaction` in `backend/tests/unit/test_transaction_service.py` — test creates income/expense correctly, test amount ≤ 0 raises `ValueError`, test unknown category_id raises `HTTPException 404`, test unknown account_id raises `HTTPException 404`; use mocked repos
- [x] T053 [P] [US2] Write integration tests for transactions API in `backend/tests/integration/test_transactions_api.py` — test `GET /api/v1/accounts/{id}/transactions` returns empty list with `total: 0`; test `POST` creates transaction and returns embedded category; test `POST` with `amount: 0` returns 422; test `POST` to unknown account returns 404
- [x] T054 [P] [US2] Write integration tests for categories API in `backend/tests/integration/test_categories_api.py` — test `GET /api/v1/categories` returns 12 root nodes each with non-empty `children` array; test each root has a non-null `color`
- [x] T055 [P] [US2] Write frontend component test in `frontend/src/__tests__/components/TransactionFormModal.test.tsx` — test modal opens with empty fields; test amount field rejects 0 and negative; test category selector shows root categories; test selecting sub-category populates form; test submit calls `createTransaction` with correct payload; use MSW
- [x] T056 [P] [US2] Write frontend page test in `frontend/src/__tests__/pages/TransactionsPage.test.tsx` — test empty state shown when no transactions; test Fab button visible; test transaction rows render amount and category chip after mock API returns data

### Implementation for User Story 2

- [x] T057 [US2] Create `backend/app/repositories/category_repository.py` — `CategoryRepository` with `get_all_as_tree() -> list[CategoryRead]`; fetches all categories in one query, builds tree in Python (root nodes collect children by parent_id); sub-category `color` echoes parent color
- [x] T058 [US2] Create `backend/app/services/category_service.py` — `CategoryService` with `get_category_tree() -> list[CategoryRead]`; wraps `CategoryRepository.get_all_as_tree()`
- [x] T059 [US2] Create `backend/app/api/v1/categories.py` — `APIRouter` with `GET /categories` → returns category tree; inject `CategoryService` via `Depends`
- [x] T060 [US2] Create `backend/app/repositories/transaction_repository.py` — `TransactionRepository` extends `BaseRepository[Transaction]`; `get_by_account(account_id, limit, offset) -> tuple[int, list[Transaction]]` (total count + paginated items ordered by date DESC, created_at DESC); `create`; join-load `category` and `category.parent` on read
- [x] T061 [US2] Create `backend/app/services/transaction_service.py` — `TransactionService` with `list_transactions(account_id, limit, offset) -> PaginatedTransactions`, `create_transaction(account_id, data: TransactionCreate) -> TransactionRead`; validate account exists (via `AccountRepository`); validate category exists (via `CategoryRepository`); amount > 0 enforced by schema but double-checked in service
- [x] T062 [US2] Create `backend/app/api/v1/transactions.py` — `APIRouter` with `GET /accounts/{account_id}/transactions?limit=100&offset=0` → list, `POST /accounts/{account_id}/transactions` → create (status 201); inject `TransactionService` via `Depends`
- [x] T063 [US2] Create `frontend/src/services/categoryService.ts` — `getCategories(): Promise<Category[]>` using `apiClient`
- [x] T064 [US2] Create `frontend/src/hooks/useCategories.ts` — `useCategories()` hook with `useQuery(['categories'], getCategories)`; categories are static (no mutations)
- [x] T065 [US2] Create `frontend/src/services/transactionService.ts` — `getTransactions(accountId, params?): Promise<PaginatedResponse<Transaction>>`, `createTransaction(accountId, data): Promise<Transaction>`; both use `apiClient`
- [x] T066 [US2] Create `frontend/src/hooks/useTransactions.ts` — `useTransactions(accountId)` hook; `useCreateTransaction(accountId)` mutation with `onSuccess` invalidating `['transactions', accountId]` and `['accounts']` (balance refresh)
- [x] T067 [US2] Create `frontend/src/components/transactions/CategoryTreeSelect.tsx` — MUI `TreeView` (or nested `Accordion`) rendering root categories as top-level nodes with their color chip; sub-categories as children; selecting a leaf node calls `onChange(categoryId)`; displays selected category name with color indicator; accessible via keyboard
- [x] T068 [US2] Create `frontend/src/components/transactions/TransactionFormModal.tsx` (add mode) — MUI `Dialog`; fields: `type` MUI `ToggleButtonGroup` (Income/Expense), `amount` TextField (positive decimal, inline validation), `date` MUI `DatePicker` or text input (YYYY-MM-DD), `CategoryTreeSelect`, `note` TextField (optional, max 500 chars); submit calls `useCreateTransaction`; reset on close; prop `mode="add"`
- [x] T069 [US2] Create `frontend/src/components/transactions/AddTransactionFab.tsx` — MUI `Fab` with AddIcon; `position: fixed`, `bottom: 32px`, `right: 32px`; `z-index: 1050`; `onClick` opens `TransactionFormModal` in add mode
- [x] T070 [US2] Create `frontend/src/components/transactions/TransactionRow.tsx` — MUI `ListItem`; left: date + note (if any); center: category `Chip` with parent color background, label = category name; right: amount with `+` green (income) or `-` red (expense) formatting
- [x] T071 [US2] Create `frontend/src/components/transactions/TransactionList.tsx` — `LoadingSpinner` while fetching; `ErrorAlert` on error; `EmptyState` when no transactions; MUI `List` of `TransactionRow`s; `AddTransactionFab` always rendered when account loaded
- [x] T072 [US2] Create `frontend/src/pages/TransactionsPage.tsx` — reads `accountId` from `useParams`; fetches account via `useAccounts` (or dedicated `useAccount(id)`); renders `Layout` with: `Typography h5` account name + current balance header, `TransactionList`, `AddTransactionFab`; back-navigation via NavBar home button

**Checkpoint**: US2 independently functional. Navigate to any account, add income/expense via modal,
see transaction in list and updated balance on home page. All US2 tests pass.

---

## Phase 5: User Story 3 — Edit Transactions (Priority: P3)

**Goal**: User taps an existing transaction row, pre-populated edit modal opens, user updates
fields, saves, and sees corrected values and recalculated balance immediately.

**Independent Test**: Navigate to account with existing transaction → click transaction row →
edit modal opens with pre-filled values → change amount from $50 to $75 → save → row shows $75
→ account balance reflects the change.

### Tests for User Story 3 (TDD — write and confirm failing BEFORE implementation)

- [x] T073 [P] [US3] Write unit tests for `TransactionService.update_transaction` in `backend/tests/unit/test_transaction_service.py` — test partial update preserves unchanged fields, test updating amount recalculates correctly on next balance query, test updating non-existent transaction raises 404
- [x] T074 [P] [US3] Write integration tests for PATCH endpoint in `backend/tests/integration/test_transactions_api.py` — test `PATCH /api/v1/accounts/{id}/transactions/{txn_id}` updates fields and returns updated resource; test amount change reflected in `GET /accounts/{id}` balance; test `PATCH` on unknown transaction returns 404; test `PATCH` with `amount: -1` returns 422

### Implementation for User Story 3

- [x] T075 [US3] Extend `backend/app/repositories/transaction_repository.py` — add `update(transaction_id, data: dict) -> Transaction`; sets `updated_at = now()` on every update; raises `HTTPException 404` for unknown id
- [x] T076 [US3] Extend `backend/app/services/transaction_service.py` — add `update_transaction(account_id, transaction_id, data: TransactionUpdate) -> TransactionRead`; validate account exists; validate transaction belongs to account; delegate to repository; re-fetch with joined category after update
- [x] T077 [US3] Extend `backend/app/api/v1/transactions.py` — add `PATCH /accounts/{account_id}/transactions/{transaction_id}` route calling `update_transaction`; return 200 with updated `TransactionRead`
- [x] T078 [US3] Extend `frontend/src/services/transactionService.ts` — add `updateTransaction(accountId, transactionId, data: UpdateTransactionRequest): Promise<Transaction>`
- [x] T079 [US3] Extend `frontend/src/hooks/useTransactions.ts` — add `useUpdateTransaction(accountId)` mutation; `onSuccess` invalidates `['transactions', accountId]` and `['accounts']`
- [x] T080 [US3] Extend `frontend/src/components/transactions/TransactionFormModal.tsx` — add `mode="edit"` prop accepting `transaction: Transaction`; pre-populate all fields from existing transaction; on submit call `useUpdateTransaction` instead of `useCreateTransaction`; prop `onClose` clears selected transaction state
- [x] T081 [US3] Extend `frontend/src/components/transactions/TransactionRow.tsx` — make row clickable; `onClick` calls `onEdit(transaction)` callback prop; add hover highlight via MUI `sx` `'&:hover': { backgroundColor: 'action.hover', cursor: 'pointer' }`
- [x] T082 [US3] Extend `frontend/src/pages/TransactionsPage.tsx` — add `selectedTransaction` state; pass `onEdit` to `TransactionList` → `TransactionRow`; open `TransactionFormModal mode="edit"` with selected transaction when state is set; clear on modal close

**Checkpoint**: All three user stories independently functional and tested. Edit flow corrects
balance immediately. All US3 tests pass.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements affecting multiple user stories; production-readiness touches.

- [x] T083 [P] Add `docker-compose.override.yml` — volume mounts for `backend/app` → `/app/app` (uvicorn `--reload`) and `frontend/src` → `/app/src` (Vite HMR); overrides CMD to enable hot-reload in development
- [x] T084 [P] Add `backend/app/api/v1/accounts.py` error handling — catch `IntegrityError` from SQLAlchemy on duplicate account name; return `HTTP 409 Conflict` with human-readable message
- [x] T085 [P] Verify all loading states render `LoadingSpinner` and all error states render `ErrorAlert` in `AccountsPage` and `TransactionsPage`; add `ErrorBoundary` wrapper in `App.tsx` as fallback for uncaught React errors
- [x] T086 [P] Add `frontend/src/__tests__/components/CategoryTreeSelect.test.tsx` — test keyboard navigation through tree (ArrowDown/Enter); test selected category visually highlighted; test color chip correct for each root category
- [x] T087 [P] Configure Vitest coverage in `vite.config.ts` — `coverage: { provider: 'v8', threshold: { lines: 80 } }`; add `npm run test:coverage` script
- [x] T088 [P] Configure pytest coverage in `pyproject.toml` — `[tool.pytest.ini_options] addopts = "--cov=app --cov-report=term-missing -m not integration"`; minimum coverage 80% enforced via `[tool.coverage.report] fail_under = 80`
- [x] T089 [P] Add `backend/tests/integration/conftest.py` — `@pytest.fixture async_test_db_session` creating an `AsyncSession` bound to `TEST_DATABASE_URL`; `@pytest.fixture async_test_client` creating `httpx.AsyncClient` with app override for `get_db`; wrap each test in a transaction that rolls back after the test (no data leakage between tests)
- [x] T090 Run `quickstart.md` validation sequence: `docker compose up --build`, verify all 7 validation steps from quickstart.md pass, document any deviations

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — start immediately; T001–T010 fully parallel
- **Phase 2 (Foundational)**: Depends on Phase 1 — **BLOCKS** all user stories
- **Phase 3 (US1)**: Depends on Phase 2 — no dependency on US2/US3
- **Phase 4 (US2)**: Depends on Phase 2 — no dependency on US1/US3 (but US1's account cards are
  the entry point; US2 can be tested by direct URL `/accounts/test-uuid`)
- **Phase 5 (US3)**: Depends on Phase 4 (edit extends the form component and PATCH endpoint built
  in US2)
- **Phase 6 (Polish)**: Depends on Phases 3–5 all complete

### Within Each User Story

1. Write tests → confirm they FAIL
2. Backend: repository → service → API router
3. Frontend: service → hook → components → page
4. Verify tests pass

### Parallel Opportunities

- All Phase 1 tasks marked [P] can run simultaneously
- All Phase 2 infrastructure tasks can run in parallel within their dependency group
- T039–T042 (US1 tests) run in parallel before US1 implementation begins
- Backend US1 (T043–T045) and frontend US1 (T046–T051) run in parallel once tests are written
- T052–T056 (US2 tests) run in parallel before US2 implementation
- Backend US2 (T057–T062) and frontend US2 (T063–T072) run in parallel once tests are written

---

## Implementation Strategy

### MVP (User Story 1 Only)

1. Phase 1: Setup
2. Phase 2: Foundational (critical — blocks all stories)
3. Phase 3: US1 — Manage Accounts
4. **STOP AND VALIDATE**: Home page shows accounts, balances compute correctly
5. Deploy/demo if ready

### Incremental Delivery

1. Setup + Foundational → infrastructure ready
2. Add US1 → accounts page functional → validate independently → demo
3. Add US2 → transactions + modal functional → validate independently → demo
4. Add US3 → editing functional → validate independently → demo
5. Phase 6 → production polish

---

## Notes

- [P] = different files, no dependencies on incomplete tasks; can run in parallel
- [USN] = user story label for traceability; maps to spec.md priorities P1/P2/P3
- Tests MUST fail before implementation is written (TDD — constitution requirement)
- Integration tests run ONLY via `backend/scripts/run_integration_tests.sh` (never bare `pytest`)
- Bare `pytest` runs unit tests only (enforced by `addopts = "-m not integration"` in pyproject.toml)
- Balance is never stored — always computed by DB aggregate; tests should verify this invariant
- Category data is read-only at runtime; seeded by Alembic migration 002
