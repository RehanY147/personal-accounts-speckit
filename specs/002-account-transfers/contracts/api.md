# API Contracts: Account Transfers

**Branch**: `002-account-transfers` | **Date**: 2026-05-26

All endpoints are under `/api/v1`. Existing contracts are noted where they change.

---

## New Endpoints

### POST `/accounts/{account_id}/transfers`

Creates a transfer from `account_id` (source) to a destination account. Atomically creates two linked transaction rows.

**Request body** (`TransferCreate`):
```json
{
  "destination_account_id": "uuid",
  "amount": "300.00",
  "date": "2026-05-26",
  "note": "Rent payment"
}
```

**Validation**:
- `destination_account_id` must differ from `account_id` (HTTP 422 if same)
- `destination_account_id` must exist (HTTP 404 if not found)
- `account_id` must exist (HTTP 404 if not found)
- `amount` > 0, max 2 decimal places
- `note` max 500 chars, optional

**Response** `201 Created` — returns the source-side transaction leg:
```json
{
  "id": "uuid-source-leg",
  "account_id": "uuid-source",
  "type": "expense",
  "amount": "300.00",
  "date": "2026-05-26",
  "note": "Rent payment",
  "category": null,
  "transfer_peer_id": "uuid-dest-leg",
  "transfer_peer_account_id": "uuid-dest",
  "created_at": "2026-05-26T...",
  "updated_at": "2026-05-26T..."
}
```

**Error responses**:
- `404 Not Found`: source or destination account not found
- `422 Unprocessable Entity`: self-transfer, zero/negative amount, missing required fields

---

## Modified Endpoints

### GET `/accounts/{account_id}/transactions`

**Changed**: `TransactionRead` response object now includes two new optional fields:

```json
{
  "id": "uuid",
  "account_id": "uuid",
  "type": "income | expense",
  "amount": "100.00",
  "date": "2026-05-26",
  "note": null,
  "category": { "id": "...", "name": "...", "color": "...", "parentId": null, "sortOrder": 1, "children": [] },
  "transfer_peer_id": null,
  "transfer_peer_account_id": null,
  "created_at": "...",
  "updated_at": "..."
}
```

For transfer legs, `category` is `null` and `transfer_peer_id` / `transfer_peer_account_id` are populated.

---

### PATCH `/accounts/{account_id}/transactions/{transaction_id}`

**Changed**: If `transaction_id` belongs to a transfer leg, the service automatically updates the peer leg with the same `amount`, `date`, and `note`.

**Additional validation for transfer legs**:
- `type` and `category_id` fields are ignored for transfer legs (silently excluded from update).

**Response**: same `TransactionRead` shape as above.

---

### DELETE `/accounts/{account_id}/transactions/{transaction_id}` *(new endpoint)*

Deletes a transaction. If the transaction is a transfer leg, atomically deletes both legs.

**Response** `204 No Content`

**Error responses**:
- `404 Not Found`: transaction not found or does not belong to `account_id`

---

## Unchanged Endpoints

- `GET /accounts` — no change
- `POST /accounts` — no change
- `GET /accounts/{account_id}` — no change (balance computation unchanged)
- `GET /categories` — no change
- `POST /accounts/{account_id}/transactions` — still valid for income/expense only; `category_id` required for this endpoint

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
  category: Category | null           // was Category (non-nullable)
  transferPeerId: string | null       // new
  transferPeerAccountId: string | null // new
  createdAt: string
  updatedAt: string
}
```

### `CreateTransferRequest` (new)
```typescript
export interface CreateTransferRequest {
  destination_account_id: string
  amount: number
  date: string
  note?: string
}
```

### `UpdateTransactionRequest` (modified)
- `type` and `category_id` fields remain but service ignores them for transfer legs.
