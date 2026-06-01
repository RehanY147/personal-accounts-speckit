# API Contracts: Loan Tracking

**Branch**: `003-loan-tracking` | **Date**: 2026-05-26

All endpoints are under `/api/v1`. Existing contracts noted where they change.

---

## New Endpoints

### GET `/loans`

Returns all loans with computed outstanding balance and account name.

**Response** `200 OK`:
```json
[
  {
    "id": "uuid",
    "borrower_name": "Alice",
    "account_id": "uuid",
    "account_name": "Checking",
    "note": null,
    "outstanding_balance": "300.00",
    "transaction_count": 2,
    "created_at": "2026-05-26T...",
    "updated_at": "2026-05-26T..."
  }
]
```

---

### POST `/loans`

Creates a loan and an initial disbursement transaction on the specified account.

**Request body** (`LoanCreate`):
```json
{
  "borrower_name": "Alice",
  "account_id": "uuid",
  "amount": "500.00",
  "date": "2026-05-26",
  "note": "Optional note"
}
```

**Validation**:
- `borrower_name`: required, 1–255 chars
- `account_id`: must reference an existing account (HTTP 404 if not found)
- `amount`: > 0, max 2 decimal places
- `date`: required, valid date
- `note`: optional, max 500 chars

**Response** `201 Created` — returns the created loan:
```json
{
  "id": "uuid",
  "borrower_name": "Alice",
  "account_id": "uuid",
  "account_name": "Checking",
  "note": null,
  "outstanding_balance": "500.00",
  "transaction_count": 1,
  "created_at": "2026-05-26T...",
  "updated_at": "2026-05-26T..."
}
```

**Error responses**:
- `404 Not Found`: account not found
- `422 Unprocessable Entity`: missing/invalid fields

---

### GET `/loans/{loan_id}`

Returns loan detail including all linked transactions.

**Response** `200 OK`:
```json
{
  "id": "uuid",
  "borrower_name": "Alice",
  "account_id": "uuid",
  "account_name": "Checking",
  "note": null,
  "outstanding_balance": "300.00",
  "transaction_count": 2,
  "created_at": "2026-05-26T...",
  "updated_at": "2026-05-26T...",
  "transactions": [
    {
      "id": "uuid",
      "account_id": "uuid",
      "type": "expense",
      "amount": "500.00",
      "date": "2026-05-26",
      "note": null,
      "loan_id": "uuid",
      "created_at": "...",
      "updated_at": "..."
    },
    {
      "id": "uuid",
      "account_id": "uuid",
      "type": "income",
      "amount": "200.00",
      "date": "2026-06-15",
      "note": "Partial repayment",
      "loan_id": "uuid",
      "created_at": "...",
      "updated_at": "..."
    }
  ]
}
```

**Error responses**:
- `404 Not Found`: loan not found

---

### DELETE `/loans/{loan_id}`

Deletes the loan and all its linked transactions (cascade). Account balances update automatically as the transactions are removed.

**Response** `204 No Content`

**Error responses**:
- `404 Not Found`: loan not found

---

### POST `/loans/{loan_id}/disbursements`

Adds a new disbursement (expense transaction) to an existing loan.

**Request body** (`LoanDisbursementCreate`):
```json
{
  "amount": "200.00",
  "date": "2026-06-01",
  "note": "Second tranche"
}
```

**Validation**:
- `loan_id`: must reference an existing loan (HTTP 404 if not found)
- `amount`: required, > 0, max 2 decimal places
- `date`: required, valid date
- `note`: optional, max 500 chars

**Response** `201 Created` — returns the updated loan (with new outstanding balance):
```json
{
  "id": "uuid",
  "borrower_name": "Alice",
  "outstanding_balance": "700.00",
  "transaction_count": 2,
  ...
}
```

**Error responses**:
- `404 Not Found`: loan not found
- `422 Unprocessable Entity`: invalid fields

---

### POST `/loans/{loan_id}/repayments`

Records a repayment (income transaction) against an existing loan.

**Request body** (`LoanRepaymentCreate`):
```json
{
  "amount": "300.00",
  "date": "2026-07-01",
  "note": "Partial repayment"
}
```

**Validation**:
- `loan_id`: must reference an existing loan (HTTP 404 if not found)
- `amount`: required, > 0, max 2 decimal places
- `date`: required, valid date
- `note`: optional, max 500 chars
- Over-repayment is allowed (outstanding balance may go negative)

**Response** `201 Created` — returns the updated loan (with new outstanding balance):
```json
{
  "id": "uuid",
  "borrower_name": "Alice",
  "outstanding_balance": "400.00",
  "transaction_count": 3,
  ...
}
```

**Error responses**:
- `404 Not Found`: loan not found
- `422 Unprocessable Entity`: invalid fields

---

## Modified Endpoints

### GET `/accounts/{account_id}/transactions` and PATCH/DELETE

**Changed**: `TransactionRead` now includes a new nullable field:

```json
{
  "id": "uuid",
  "account_id": "uuid",
  "type": "income | expense",
  "amount": "500.00",
  "date": "2026-05-26",
  "note": null,
  "category": null,
  "transfer_peer_id": null,
  "transfer_peer_account_id": null,
  "loan_id": "uuid-or-null",
  "created_at": "...",
  "updated_at": "..."
}
```

For loan-linked transactions: `loan_id` is populated, `category` is `null`, `transfer_peer_id` is `null`.

**PATCH behaviour**: if a transaction has `loan_id IS NOT NULL`, the `type` and `category_id` fields are ignored (same guard as transfer legs). Only `amount`, `date`, `note` may be updated. The loan's computed balance automatically reflects the new amount.

**DELETE behaviour**: deleting a loan-linked transaction is allowed through the regular transaction delete endpoint. The loan record persists; its outstanding balance recalculates. The frontend should warn the user that this affects the loan balance.

---

## Frontend Type Changes

### `Transaction` interface (updated)
```typescript
export interface Transaction {
  id: string
  accountId: string
  type: 'income' | 'expense'
  amount: number
  date: string
  note: string | null
  category: Category | null
  transferPeerId: string | null
  transferPeerAccountId: string | null
  loanId: string | null           // new
  createdAt: string
  updatedAt: string
}
```

### `Loan` interface (new)
```typescript
export interface Loan {
  id: string
  borrowerName: string
  accountId: string
  accountName: string
  note: string | null
  outstandingBalance: number
  transactionCount: number
  createdAt: string
  updatedAt: string
}

export interface LoanDetail extends Loan {
  transactions: LoanTransaction[]
}

export interface LoanTransaction {
  id: string
  accountId: string
  type: 'income' | 'expense'
  amount: number
  date: string
  note: string | null
  loanId: string
  createdAt: string
  updatedAt: string
}
```

### New request interfaces
```typescript
export interface CreateLoanRequest {
  borrower_name: string
  account_id: string
  amount: number
  date: string
  note?: string
}

export interface LoanDisbursementRequest {
  amount: number
  date: string
  note?: string
}

export interface LoanRepaymentRequest {
  amount: number
  date: string
  note?: string
}
```
