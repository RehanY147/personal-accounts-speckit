# Quickstart: Personal Expense & Account Manager

**Branch**: `001-expense-account-manager` | **Date**: 2026-05-26

---

## Prerequisites

- Docker Desktop ≥ 4.x (includes Docker Compose v2)
- Node.js ≥ 20 (for local frontend dev without Docker)
- Python ≥ 3.12 (for local backend dev without Docker)
- Git

---

## One-Command Start (Docker Compose)

```bash
# Clone and start all services
git clone <repo-url> personal-accounts
cd personal-accounts

# Copy environment template
cp .env.example .env

# Start database, backend, and frontend
docker compose up --build
```

Services after startup:
| Service  | URL                        |
|----------|----------------------------|
| Frontend | http://localhost:5173      |
| Backend  | http://localhost:8000      |
| API Docs | http://localhost:8000/docs |
| DB       | localhost:5432             |

To stop: `docker compose down`

To stop and remove volumes: `docker compose down -v`

---

## Environment Variables (.env.example)

```env
# Database
POSTGRES_DB=expense_manager
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_HOST=db
POSTGRES_PORT=5432

# Backend
DATABASE_URL=postgresql+asyncpg://postgres:postgres@db:5432/expense_manager
ALLOWED_ORIGINS=http://localhost:5173

# Frontend (Vite)
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

---

## Local Development (without Docker)

### Backend

```bash
cd backend

# Create virtual environment
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment (copy and edit)
cp .env.example .env
# Set DATABASE_URL to point to a local or Docker PostgreSQL instance

# Run migrations
alembic upgrade head

# Start dev server
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend

npm install
cp .env.example .env.local
# Set VITE_API_BASE_URL=http://localhost:8000/api/v1

npm run dev
# Vite dev server at http://localhost:5173
```

---

## Running Tests

### Backend — Unit Tests (no database required)

```bash
cd backend
source .venv/bin/activate
pytest tests/unit/ -v
```

Unit tests mock all repository dependencies. No Docker or database connection needed.

### Backend — Integration Tests (requires Docker)

```bash
cd backend
chmod +x scripts/run_integration_tests.sh
./scripts/run_integration_tests.sh
```

This script:
1. Starts a fresh PostgreSQL container (`expense_manager_test` DB)
2. Waits for the container health check
3. Runs `alembic upgrade head` against the test DB
4. Seeds reference categories
5. Executes `pytest tests/integration/ -v`
6. Tears down the container regardless of test outcome

### Frontend Tests

```bash
cd frontend
npm run test          # run all component tests (Vitest)
npm run test:coverage # with coverage report
```

---

## Database Migrations

```bash
cd backend

# Create a new migration
alembic revision --autogenerate -m "describe_change"

# Apply all pending migrations
alembic upgrade head

# Roll back one migration
alembic downgrade -1
```

---

## Validating the Setup

After `docker compose up --build`:

1. Open http://localhost:5173 — accounts page loads (empty state shown)
2. Open http://localhost:8000/docs — FastAPI Swagger UI available
3. `GET http://localhost:8000/api/v1/categories` — returns 12 root categories with sub-categories
4. Create an account via the UI and verify it appears on the home page
5. Navigate to the account, add a transaction, and verify the balance updates

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Backend exits with "could not connect to server" | DB container not ready yet; `docker compose restart backend` |
| Frontend shows CORS error | Verify `ALLOWED_ORIGINS` in `.env` matches frontend URL |
| Alembic "Target database is not up to date" | Run `alembic upgrade head` manually |
| Port 5432 already in use | Stop local PostgreSQL or change `POSTGRES_PORT` in `.env` |
