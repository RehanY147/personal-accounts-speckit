# Research: Personal Expense & Account Manager

**Branch**: `001-expense-account-manager` | **Date**: 2026-05-26

---

## Technology Stack Decisions

### Backend ORM

**Decision**: SQLAlchemy 2.0 (async) + Alembic for migrations

**Rationale**: SQLAlchemy 2.0 provides first-class async support via `asyncpg` driver, full
compatibility with FastAPI's async request handlers, and mature migration tooling through Alembic.
SQLModel (alternative) is a thin wrapper over SQLAlchemy and adds overhead without benefit at this
scope.

**Alternatives considered**:
- SQLModel: Cleaner syntax but alpha-quality for complex async queries; rejected due to maturity
- Tortoise ORM: Django-like but less integrated with FastAPI patterns; rejected
- Raw asyncpg: No ORM abstraction; rejected for violating Repository pattern (SRP)

---

### Frontend State Management

**Decision**: React Query (TanStack Query v5) for server state; React `useState`/`useContext`
for local UI state only

**Rationale**: React Query eliminates manual loading/error state boilerplate, provides caching and
background refetch, and maps directly to the REST API resource model (accounts, transactions,
categories). No global state manager (Redux, Zustand) needed — the only shared state is server
data, which React Query handles.

**Alternatives considered**:
- Redux Toolkit: Overkill for a single-user CRUD app; rejected
- Zustand: Reasonable but unnecessary layer when React Query covers 90% of state needs; rejected
- SWR: Fewer features than React Query; rejected

---

### Frontend Testing

**Decision**: Vitest + React Testing Library + MSW (Mock Service Worker)

**Rationale**: Vitest runs natively in the Vite ecosystem with zero config overhead. React Testing
Library enforces behaviour-driven tests over implementation details. MSW intercepts API calls at
the network level, providing realistic integration tests without hitting a real server.

**Alternatives considered**:
- Jest: Requires additional Vite/ESM config; rejected in favour of native Vitest
- Cypress: E2E only; reserved for future smoke tests; out of scope for component tests

---

### Backend Testing

**Decision**: pytest + pytest-asyncio for unit tests; separate `run_integration_tests` script
using Docker for integration tests

**Rationale**: pytest is the de-facto standard for Python testing. Unit tests run in isolation with
mocked repositories (no DB connection needed). Integration tests require a live PostgreSQL instance
— a dedicated script (`backend/scripts/run_integration_tests.sh`) starts a Docker container,
applies Alembic migrations, seeds reference data (categories), runs the integration suite, and
tears down the container. This ensures clean state and no pollution of the development DB.

**Test separation strategy**:
- `backend/tests/unit/` — pure functions, services with mocked repositories; run via `pytest`
- `backend/tests/integration/` — API endpoint tests against a live PostgreSQL container; run
  exclusively via `backend/scripts/run_integration_tests.sh`
- pytest marks: `@pytest.mark.unit` and `@pytest.mark.integration` prevent accidental cross-runs

---

### Containerisation

**Decision**: Docker Compose with three services: `db` (PostgreSQL 16-alpine), `backend`
(FastAPI + uvicorn), `frontend` (Vite dev server in development; multi-stage Nginx build for
production)

**Rationale**: Docker Compose `up` achieves the one-command startup requirement. A `depends_on`
health-check on the `db` service ensures the backend waits for PostgreSQL to be ready. Separate
Dockerfiles per service (not a monorepo single Dockerfile) maintain SRP at the infrastructure
level.

**Port assignments**:
- `db`: 5432 (internal only, not exposed in production profile)
- `backend`: 8000
- `frontend`: 5173 (dev) / 80 (production)

---

### Material UI Version

**Decision**: MUI v6 (latest stable)

**Rationale**: MUI v6 ships with CSS-in-JS removed as default (Emotion still available), better
tree-shaking, and updated component APIs. The `ThemeProvider` + `createTheme` pattern enables
consistent design tokens (colours, typography, spacing) across all components in a single file.

---

### Category Color Strategy

**Decision**: Twelve predefined root categories, each with a unique brand color from the MUI
color palette. Sub-categories inherit parent color with 15% lightness increase for visual
differentiation.

| Root Category    | Color Token      | Hex       |
|------------------|------------------|-----------|
| Housing          | Blue 600         | `#1E88E5` |
| Food & Dining    | Deep Orange 500  | `#FF5722` |
| Transportation   | Green 600        | `#43A047` |
| Health           | Pink 500         | `#E91E63` |
| Entertainment    | Purple 500       | `#9C27B0` |
| Shopping         | Orange 600       | `#FB8C00` |
| Personal Care    | Cyan 500         | `#00BCD4` |
| Education        | Indigo 500       | `#3F51B5` |
| Travel           | Teal 500         | `#009688` |
| Finance          | Blue Grey 500    | `#607D8B` |
| Income           | Light Green 600  | `#7CB342` |
| Other            | Grey 500         | `#9E9E9E` |

---

### Database Design Notes

- All primary keys are UUIDs (PostgreSQL `uuid` type with `gen_random_uuid()` default) to avoid
  sequential ID enumeration.
- `amount` stored as `NUMERIC(15, 2)` — no floating-point precision errors.
- Account `current_balance` is NOT stored as a column; it is always computed at query time via a
  PostgreSQL aggregate on transactions + initial_balance. This prevents stale balance bugs.
- Categories are seeded via Alembic data migration and are immutable at runtime (no user CRUD).
- Soft-delete is out of scope for v1; hard delete is also out of scope (spec explicitly excludes
  delete functionality).

---

## Resolved Clarifications

All technical decisions are fully resolved from user input and research. No open items remain.
