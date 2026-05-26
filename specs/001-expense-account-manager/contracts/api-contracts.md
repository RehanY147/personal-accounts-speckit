# API Contracts: Personal Expense & Account Manager

**Branch**: `001-expense-account-manager` | **Date**: 2026-05-26
**Base URL**: `http://localhost:8000/api/v1`
**Content-Type**: `application/json` (all requests and responses)

---

## Common Response Shapes

### Error Response

```json
{
  "detail": "Human-readable error message"
}
```

HTTP status codes used:
- `200 OK` — successful GET/PATCH
- `201 Created` — successful POST
- `404 Not Found` — resource not found
- `422 Unprocessable Entity` — validation error (Pydantic)

### Validation Error Response (FastAPI standard)

```json
{
  "detail": [
    {
      "loc": ["body", "amount"],
      "msg": "ensure this value is greater than 0",
      "type": "value_error.number.not_gt"
    }
  ]
}
```

---

## Accounts

### GET /api/v1/accounts

List all accounts with computed current balance.

**Response 200**:

```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "Main Checking",
    "initial_balance": "1500.00",
    "current_balance": "2350.75",
    "created_at": "2026-05-20T10:00:00Z"
  }
]
```

---

### POST /api/v1/accounts

Create a new account.

**Request body**:

```json
{
  "name": "Savings Account",
  "initial_balance": 5000.00
}
```

Field rules:
- `name`: required, 1–100 characters
- `initial_balance`: optional, default `0.00`, any decimal value

**Response 201**:

```json
{
  "id": "660e8400-e29b-41d4-a716-446655440001",
  "name": "Savings Account",
  "initial_balance": "5000.00",
  "current_balance": "5000.00",
  "created_at": "2026-05-26T09:00:00Z"
}
```

---

### GET /api/v1/accounts/{account_id}

Get a single account by ID.

**Response 200**: same shape as individual item in GET /api/v1/accounts list.

**Response 404**:

```json
{ "detail": "Account not found" }
```

---

## Transactions

### GET /api/v1/accounts/{account_id}/transactions

List all transactions for an account, ordered by `date DESC`, then `created_at DESC`.

**Query parameters** (optional, for future extension):
- `limit` (integer, default 100, max 500)
- `offset` (integer, default 0)

**Response 200**:

```json
{
  "total": 42,
  "items": [
    {
      "id": "770e8400-e29b-41d4-a716-446655440002",
      "account_id": "550e8400-e29b-41d4-a716-446655440000",
      "type": "expense",
      "amount": "45.50",
      "date": "2026-05-25",
      "note": "Weekly groceries",
      "category": {
        "id": "cat-food-groceries",
        "name": "Groceries",
        "color": "#FF5722",
        "parent_id": "cat-food"
      },
      "created_at": "2026-05-25T18:30:00Z",
      "updated_at": "2026-05-25T18:30:00Z"
    }
  ]
}
```

**Response 404**: `{ "detail": "Account not found" }`

---

### POST /api/v1/accounts/{account_id}/transactions

Add a new transaction to an account.

**Request body**:

```json
{
  "type": "expense",
  "amount": 45.50,
  "date": "2026-05-25",
  "category_id": "cat-food-groceries",
  "note": "Weekly groceries"
}
```

Field rules:
- `type`: required, must be `"income"` or `"expense"`
- `amount`: required, must be > 0
- `date`: required, ISO date format `YYYY-MM-DD`
- `category_id`: required, must be a valid Category UUID
- `note`: optional, max 500 characters

**Response 201**: Full transaction object (same as item in GET list, with embedded `category`).

**Response 404**: `{ "detail": "Account not found" }`

**Response 422**: Validation error (invalid amount, unknown type, etc.)

---

### PATCH /api/v1/accounts/{account_id}/transactions/{transaction_id}

Update an existing transaction. All fields are optional (partial update).

**Request body** (all fields optional):

```json
{
  "type": "income",
  "amount": 1200.00,
  "date": "2026-05-26",
  "category_id": "cat-income-salary",
  "note": "May salary"
}
```

**Response 200**: Full updated transaction object.

**Response 404** (either account or transaction not found):

```json
{ "detail": "Transaction not found" }
```

---

## Categories

### GET /api/v1/categories

Return full category tree. Root categories contain their sub-categories inline.

**Response 200**:

```json
[
  {
    "id": "cat-housing",
    "name": "Housing",
    "color": "#1E88E5",
    "parent_id": null,
    "sort_order": 1,
    "children": [
      {
        "id": "cat-housing-rent",
        "name": "Rent / Mortgage",
        "color": "#1E88E5",
        "parent_id": "cat-housing",
        "sort_order": 1,
        "children": []
      }
    ]
  }
]
```

Note: `color` on sub-categories echoes the parent's color (resolved server-side for convenience).
The `children` array is always present but may be empty for leaf nodes.

---

## CORS Configuration

The FastAPI backend MUST allow requests from the frontend origin:
- Development: `http://localhost:5173`
- The allowed origin is configurable via the `ALLOWED_ORIGINS` environment variable.
