# Expense Account Manager

> **Built with [Spec Kit](https://github.com/speckit-dev/speckit)** — a spec-driven development workflow for Claude Code. Every feature in this project was implemented by writing a natural-language specification first, generating a structured plan and task breakdown from it, then executing implementation via `/speckit-implement`. No feature was coded without a spec. See the `specs/` directory for all feature artifacts.

---

A personal finance tracker for managing accounts, transactions, transfers, and loans. Single-user, self-hosted, runs entirely in Docker.

## Features

- **Accounts** — create and manage multiple named accounts with running balances
- **Transactions** — categorized income and expense entries per account; hierarchical category tree
- **Transfers** — move money between accounts; both legs created atomically, balance stays consistent
- **Loans** — lend money from an account to a named borrower; track disbursements and repayments; live outstanding balance computed from linked transactions

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.12, FastAPI, SQLAlchemy 2.0 async, Pydantic v2, Alembic |
| Database | PostgreSQL 16 |
| Frontend | React 18, TypeScript 5, MUI v6, TanStack Query v5, React Router v6, Vite 5 |
| Runtime | Docker Compose |

## Quick Start

**Prerequisites**: Docker and Docker Compose installed.

```bash
# Clone and start everything
git clone <repo-url>
cd personal-accounts-speckit
docker compose up --build
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API docs (Swagger) | http://localhost:8000/docs |

The backend auto-runs `alembic upgrade head` on startup — no manual migration step needed.

## Development

### Backend

```bash
cd backend

# Install dependencies
pip install -e ".[dev]"

# Run unit tests (no DB required)
pytest

# Run integration tests (requires running PostgreSQL)
pytest -m integration
```

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev

# Run tests
npm test

# Run tests with coverage
npm run test:coverage
```

### Environment Variables

Copy and adjust as needed:

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql+asyncpg://postgres:postgres@db:5432/expense_manager` | Async DB connection string |
| `ALLOWED_ORIGINS` | `http://localhost:5173` | CORS allowed origins (comma-separated) |
| `VITE_API_BASE_URL` | `http://localhost:8000/api/v1` | Frontend API base URL |

## API

Base path: `/api/v1`

| Resource | Endpoints |
|----------|-----------|
| Accounts | `GET/POST /accounts`, `GET/PUT/DELETE /accounts/{id}` |
| Transactions | `GET/POST /accounts/{id}/transactions`, `PATCH/DELETE /accounts/{id}/transactions/{tx_id}` |
| Categories | `GET /categories` |
| Transfers | `POST /transfers` |
| Loans | `GET/POST /loans`, `GET/DELETE /loans/{id}`, `POST /loans/{id}/disbursements`, `POST /loans/{id}/repayments` |

Full interactive docs at `/docs` when running.

## Project Structure

```
├── backend/
│   ├── alembic/versions/       # DB migrations (001–004)
│   ├── app/
│   │   ├── api/v1/             # FastAPI routers
│   │   ├── models/             # SQLAlchemy ORM models
│   │   ├── repositories/       # Data access layer
│   │   ├── schemas/            # Pydantic request/response models
│   │   └── services/           # Business logic
│   └── tests/
│       ├── unit/               # Pure unit tests (mocked repos)
│       └── integration/        # Tests against live PostgreSQL
├── frontend/
│   ├── src/
│   │   ├── components/         # React components by domain
│   │   ├── hooks/              # TanStack Query hooks
│   │   ├── pages/              # Route-level page components
│   │   ├── services/           # Axios API clients
│   │   └── types/              # TypeScript interfaces
│   └── src/__tests__/          # Vitest + Testing Library tests
└── specs/                      # Spec Kit feature artifacts
    ├── 001-*/                  # Initial account management
    ├── 002-*/                  # Transfers feature
    └── 003-loan-tracking/      # Loans feature (spec, plan, tasks, contracts)
```

## Key Design Decisions

- **Loan balance never stored** — always computed as `SUM(expense txs) - SUM(income txs)` over linked transactions. Edits to transactions automatically reflect without any sync logic.
- **Atomic loan deletion** — `ON DELETE CASCADE` on `transactions.loan_id → loans.id` at the DB level. Deleting a loan removes all linked transactions in a single DB transaction.
- **Transfer and loan legs are mutually exclusive** — a transaction has either `transfer_peer_id IS NOT NULL` or `loan_id IS NOT NULL`, never both.
- **Shared AsyncSession** — all repositories within a request share one `AsyncSession` via FastAPI DI. Loan creation uses `flush()` to get the loan PK, then `commit()` in the transaction repo — both records land in the same atomic commit.
- **camelCase on the wire** — Axios response interceptor converts all snake_case API fields to camelCase; request interceptor converts back. Frontend code uses camelCase throughout.

## How This Was Built

All features were developed using [Spec Kit](https://github.com/speckit-dev/speckit) — a spec-driven development workflow integrated with Claude Code. The process for each feature:

1. `/speckit-specify` — write a natural-language feature description; Claude produces a structured spec with user stories, acceptance criteria, and success metrics
2. `/speckit-plan` — generates research notes, data model, API contracts, and an implementation plan
3. `/speckit-tasks` — breaks the plan into a prioritized, dependency-ordered task list with TDD sequencing
4. `/speckit-implement` — executes all tasks: migration, models, repository, service, API endpoints, unit tests, integration tests, frontend types, hooks, components, and routing

Every spec artifact lives in `specs/` alongside the source code, giving full traceability from user story to deployed feature.
