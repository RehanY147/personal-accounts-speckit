# Implementation Plan: Personal Expense & Account Manager

**Branch**: `001-expense-account-manager` | **Date**: 2026-05-26
**Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/001-expense-account-manager/spec.md`

---

## Summary

Build a full-stack web application for personal financial tracking. Users manage multiple accounts
(each with an opening balance), record income and expense transactions classified by a two-level
color-coded category tree, and view live balances. The frontend is React + TypeScript + MUI v6
served by Vite. The backend is Python FastAPI with async SQLAlchemy 2.0, PostgreSQL 16, and
Alembic migrations. All services run via Docker Compose. Backend tests are split into isolated
unit tests (no DB) and Docker-orchestrated integration tests.

---

## Technical Context

**Language/Version**: Python 3.12 (backend); TypeScript 5.x / Node.js 20 (frontend)

**Primary Dependencies**:
- Backend: FastAPI, SQLAlchemy 2.0 (async), asyncpg, Alembic, Pydantic v2, uvicorn
- Frontend: React 18, Vite 5, MUI v6, TanStack Query v5, React Router v6

**Storage**: PostgreSQL 16 (Docker container)

**Testing**:
- Backend unit: pytest, pytest-asyncio (mocked repositories, no DB)
- Backend integration: pytest, httpx (async test client), Docker-managed PostgreSQL
  via `backend/scripts/run_integration_tests.sh`
- Frontend: Vitest, React Testing Library, MSW

**Target Platform**: Modern desktop browsers (Chrome, Firefox, Edge — latest 2 versions);
Docker Desktop on developer machines

**Project Type**: Web application (React SPA + REST API backend)

**Performance Goals**: All API responses < 500ms p95 for datasets up to 10,000 transactions
per account; page load < 2s on localhost

**Constraints**: Single-user only; no authentication in v1; desktop-first layout (1280px+
primary viewport); balance computed from DB aggregates (never stored as column)

**Scale/Scope**: Single user, up to 50 accounts, up to 50,000 total transactions

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-checked after Phase 1 design — see below.*

### Pre-Phase 0 Check

| Principle | Status | Evidence |
|-----------|--------|---------|
| I. Code Quality | ✅ PASS | Repository pattern enforces SRP across layers; FastAPI dependency injection; async throughout; error handling via HTTPException at API boundary |
| II. Code Readability | ✅ PASS | Named constants for category colors and DB enum values; TypeScript strict types; no magic strings; file structure mirrors domain (accounts, transactions, categories) |
| III. SOLID Principles | ✅ PASS | SRP: Router → Service → Repository → Model; DIP: services depend on repository abstractions injected by FastAPI DI; ISP: separate Pydantic schemas for Create/Update/Read; OCP: new transaction types or categories extend without modifying existing routers |
| IV. UX Consistency | ✅ PASS | MUI ThemeProvider enforces single design token set; all loading/empty/error states designed (FR-014); inline validation on form fields; consistent error toast pattern |
| V. Testing Standards | ✅ PASS | TDD workflow: tests written before implementation; unit/integration separation enforced by pytest marks and directory structure; Docker integration test script ensures clean state; 80% coverage target enforced in CI config |

**GATE RESULT: ALL PASS — Phase 0 research may proceed.**

### Post-Phase 1 Re-check

No design decisions in Phase 1 introduced violations. Computed-balance approach (aggregate query,
never stored) prevents data integrity issues. Category tree (2-level max) enforced at application
layer satisfies OCP — adding a third level requires only a new repository query, not modification
of existing service logic.

**GATE RESULT: ALL PASS — Implementation may proceed.**

---

## Project Structure

### Documentation (this feature)

```text
specs/001-expense-account-manager/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/
│   └── api-contracts.md # Phase 1 output
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── router.py               # mounts all sub-routers
│   │       ├── accounts.py             # GET/POST /accounts
│   │       ├── transactions.py         # GET/POST/PATCH /accounts/{id}/transactions
│   │       └── categories.py           # GET /categories
│   ├── core/
│   │   ├── config.py                   # env-based Settings (pydantic-settings)
│   │   └── database.py                 # async engine + session factory
│   ├── models/
│   │   ├── account.py                  # SQLAlchemy Account ORM model
│   │   ├── transaction.py              # SQLAlchemy Transaction ORM model
│   │   └── category.py                 # SQLAlchemy Category ORM model
│   ├── schemas/
│   │   ├── account.py                  # AccountCreate, AccountRead
│   │   ├── transaction.py              # TransactionCreate, TransactionUpdate, TransactionRead
│   │   └── category.py                 # CategoryRead (tree node)
│   ├── services/
│   │   ├── account_service.py          # business logic for accounts
│   │   ├── transaction_service.py      # business logic for transactions
│   │   └── category_service.py         # category tree builder
│   ├── repositories/
│   │   ├── base_repository.py          # abstract base with common CRUD interface
│   │   ├── account_repository.py       # DB queries for accounts (incl. balance aggregate)
│   │   ├── transaction_repository.py   # DB queries for transactions
│   │   └── category_repository.py      # category tree fetch + seed
│   └── main.py                         # FastAPI app factory, CORS, router mounting
├── alembic/
│   ├── versions/
│   │   ├── 001_initial_schema.py       # accounts, categories, transactions tables
│   │   └── 002_seed_categories.py      # data migration: seed all predefined categories
│   └── env.py
├── tests/
│   ├── conftest.py                     # shared fixtures (unit mocks, integration DB session)
│   ├── unit/
│   │   ├── test_account_service.py
│   │   ├── test_transaction_service.py
│   │   └── test_category_service.py
│   └── integration/
│       ├── conftest.py                 # async test client + DB session fixture
│       ├── test_accounts_api.py
│       ├── test_transactions_api.py
│       └── test_categories_api.py
├── scripts/
│   ├── run_integration_tests.sh        # orchestrates Docker DB + pytest integration suite
│   └── run_integration_tests.ps1       # Windows equivalent
├── pyproject.toml                      # dependencies, pytest config, coverage settings
├── alembic.ini
├── Dockerfile
└── .env.example

frontend/
├── src/
│   ├── components/
│   │   ├── layout/
│   │   │   ├── NavBar.tsx              # top navigation bar with home button
│   │   │   └── Layout.tsx              # page wrapper applying NavBar + content area
│   │   ├── accounts/
│   │   │   ├── AccountCard.tsx         # MUI Card showing name + balance
│   │   │   ├── AccountList.tsx         # grid of AccountCards + empty state
│   │   │   └── CreateAccountDialog.tsx # MUI Dialog form for new account
│   │   ├── transactions/
│   │   │   ├── TransactionList.tsx     # scrollable list of transaction rows
│   │   │   ├── TransactionRow.tsx      # single row with category chip + amount
│   │   │   ├── TransactionFormModal.tsx# shared modal for add AND edit
│   │   │   ├── AddTransactionFab.tsx   # MUI Fab (floating action button)
│   │   │   └── CategoryTreeSelect.tsx  # nested MUI TreeView category picker
│   │   └── common/
│   │       ├── EmptyState.tsx          # reusable empty-state illustration + message
│   │       ├── LoadingSpinner.tsx      # centered MUI CircularProgress
│   │       └── ErrorAlert.tsx          # MUI Alert for API error display
│   ├── pages/
│   │   ├── AccountsPage.tsx            # home page — renders AccountList
│   │   └── TransactionsPage.tsx        # account detail — renders TransactionList + Fab
│   ├── services/
│   │   ├── apiClient.ts                # axios instance with base URL from env
│   │   ├── accountService.ts           # API calls for /accounts
│   │   ├── transactionService.ts       # API calls for /accounts/{id}/transactions
│   │   └── categoryService.ts          # API call for /categories
│   ├── hooks/
│   │   ├── useAccounts.ts              # TanStack Query hooks for accounts
│   │   ├── useTransactions.ts          # TanStack Query hooks for transactions
│   │   └── useCategories.ts            # TanStack Query hook for category tree
│   ├── types/
│   │   ├── account.ts
│   │   ├── transaction.ts
│   │   └── category.ts
│   ├── theme/
│   │   └── theme.ts                    # MUI createTheme — typography, palette, spacing
│   ├── App.tsx                         # React Router routes + QueryClientProvider
│   └── main.tsx                        # Vite entry point
├── src/__tests__/
│   ├── components/
│   │   ├── AccountCard.test.tsx
│   │   ├── TransactionFormModal.test.tsx
│   │   └── CategoryTreeSelect.test.tsx
│   └── pages/
│       ├── AccountsPage.test.tsx
│       └── TransactionsPage.test.tsx
├── index.html
├── vite.config.ts
├── tsconfig.json
├── package.json
└── Dockerfile

docker-compose.yml         # db + backend + frontend (development)
docker-compose.override.yml# local dev overrides (volume mounts, hot reload)
.env.example
```

**Structure Decision**: Web application (Option 2). Separate `backend/` and `frontend/`
directories at repository root. Each has its own Dockerfile. Docker Compose at repository root
orchestrates all services.

---

## Integration Test Script Design

`backend/scripts/run_integration_tests.sh` (and `.ps1` equivalent):

```
1. docker run -d --name expense_test_db -e POSTGRES_* -p 5433:5432 postgres:16-alpine
2. Wait for health: until pg_isready -h localhost -p 5433; do sleep 1; done
3. export TEST_DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5433/expense_test
4. alembic upgrade head  (against TEST_DATABASE_URL)
5. pytest tests/integration/ -v -m integration
6. EXIT_CODE=$?
7. docker stop expense_test_db && docker rm expense_test_db
8. exit $EXIT_CODE   (propagates test failure to CI)
```

Pytest marks enforce separation:
- Unit tests: `@pytest.mark.unit` — run with `pytest tests/unit/`
- Integration tests: `@pytest.mark.integration` — run ONLY via the script

`pyproject.toml` configures `addopts = "-m not integration"` so bare `pytest` never accidentally
runs integration tests without the DB.

---

## Complexity Tracking

> No constitution violations. Table not required.
