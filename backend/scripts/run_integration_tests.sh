#!/usr/bin/env bash
set -euo pipefail

CONTAINER_NAME="expense_test_db"
TEST_PORT="5433"
TEST_DB="expense_test"
TEST_USER="postgres"
TEST_PASS="postgres"

cleanup() {
  echo "[test] Stopping test database container..."
  docker stop "$CONTAINER_NAME" 2>/dev/null || true
  docker rm "$CONTAINER_NAME" 2>/dev/null || true
}
trap cleanup EXIT

echo "[test] Starting PostgreSQL test container on port $TEST_PORT..."
docker run -d \
  --name "$CONTAINER_NAME" \
  -e POSTGRES_DB="$TEST_DB" \
  -e POSTGRES_USER="$TEST_USER" \
  -e POSTGRES_PASSWORD="$TEST_PASS" \
  -p "$TEST_PORT:5432" \
  postgres:16-alpine

echo "[test] Waiting for database to be ready..."
until docker exec "$CONTAINER_NAME" pg_isready -U "$TEST_USER" -d "$TEST_DB" > /dev/null 2>&1; do
  sleep 1
done
echo "[test] Database ready."

export TEST_DATABASE_URL="postgresql+asyncpg://$TEST_USER:$TEST_PASS@localhost:$TEST_PORT/$TEST_DB"
export DATABASE_URL="$TEST_DATABASE_URL"

echo "[test] Running Alembic migrations..."
alembic upgrade head

echo "[test] Running integration tests..."
pytest tests/integration/ -v -m integration
EXIT_CODE=$?

echo "[test] Done. Exit code: $EXIT_CODE"
exit $EXIT_CODE
