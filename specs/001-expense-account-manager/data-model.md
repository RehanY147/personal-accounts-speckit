# Data Model: Personal Expense & Account Manager

**Branch**: `001-expense-account-manager` | **Date**: 2026-05-26

---

## Entity Relationship Overview

```
Category (1) ──< (many) Category          [self-referential: root → sub]
Account  (1) ──< (many) Transaction
Category (1) ──< (many) Transaction
```

---

## Entities

### Account

Represents a named financial account with an opening balance. Current balance is derived, not stored.

| Field            | Type           | Constraints                          | Notes                                  |
|------------------|----------------|--------------------------------------|----------------------------------------|
| `id`             | UUID           | PK, default gen_random_uuid()        |                                        |
| `name`           | VARCHAR(100)   | NOT NULL, UNIQUE per user (for v1)   | Account display name                   |
| `initial_balance`| NUMERIC(15,2)  | NOT NULL, default 0.00               | Opening balance; can be negative       |
| `created_at`     | TIMESTAMPTZ    | NOT NULL, default now()              |                                        |

**Derived field** (computed at query, never stored):

- `current_balance = initial_balance + SUM(amount WHERE type='income') − SUM(amount WHERE type='expense')`

**Validation rules**:
- `name`: 1–100 characters, non-empty after trimming
- `initial_balance`: Any decimal value including negative (e.g., an account starting in overdraft)

---

### Category

Represents a two-level taxonomy for classifying transactions. Root categories carry the color;
sub-categories reference their parent.

| Field       | Type         | Constraints                              | Notes                                     |
|-------------|--------------|------------------------------------------|-------------------------------------------|
| `id`        | UUID         | PK, default gen_random_uuid()            |                                           |
| `name`      | VARCHAR(100) | NOT NULL                                 | Display name                              |
| `color`     | VARCHAR(7)   | NULL for sub-categories; hex e.g. #1E88E5| Root only; sub-categories inherit at runtime |
| `parent_id` | UUID         | FK → Category(id), NULL for root         | NULL = root category                      |
| `sort_order`| SMALLINT     | NOT NULL, default 0                      | Controls display order within level       |

**Constraints**:
- `parent_id` MUST be NULL or point to a row where `parent_id IS NULL` (enforced at application
  layer — max 2 levels deep)
- `color` MUST be set when `parent_id IS NULL` (root); MUST be NULL when `parent_id IS NOT NULL`
- Categories are seeded once via data migration and are read-only at runtime

**Predefined root categories and sub-categories**:

```
Housing (#1E88E5)
  ├── Rent / Mortgage
  ├── Utilities
  ├── Internet & Phone
  ├── Maintenance & Repairs
  └── Home Insurance

Food & Dining (#FF5722)
  ├── Groceries
  ├── Restaurants & Takeout
  ├── Coffee & Drinks
  └── Work Lunches

Transportation (#43A047)
  ├── Fuel
  ├── Public Transit
  ├── Ride-sharing
  ├── Parking
  ├── Vehicle Maintenance
  └── Vehicle Insurance

Health (#E91E63)
  ├── Doctor & Specialist
  ├── Pharmacy & Medication
  ├── Dental
  ├── Vision
  ├── Gym & Fitness
  └── Health Insurance

Entertainment (#9C27B0)
  ├── Streaming Services
  ├── Movies & Events
  ├── Hobbies
  ├── Books & Music
  └── Games

Shopping (#FB8C00)
  ├── Clothing & Accessories
  ├── Electronics
  ├── Household Items
  └── Gifts

Personal Care (#00BCD4)
  ├── Haircut & Grooming
  ├── Skincare & Beauty
  └── Wellness & Spa

Education (#3F51B5)
  ├── Tuition & Courses
  ├── Books & Supplies
  └── Online Learning

Travel (#009688)
  ├── Flights
  ├── Accommodation
  ├── Car Rental
  └── Activities & Tours

Finance (#607D8B)
  ├── Bank Fees
  ├── Loan Repayment
  ├── Investment
  └── Tax

Income (#7CB342)
  ├── Salary
  ├── Freelance
  ├── Investment Returns
  ├── Rental Income
  └── Other Income

Other (#9E9E9E)
  └── Miscellaneous
```

---

### Transaction

Represents a single financial event (income or expense) linked to an account and a category.

| Field        | Type          | Constraints                              | Notes                              |
|--------------|---------------|------------------------------------------|------------------------------------|
| `id`         | UUID          | PK, default gen_random_uuid()            |                                    |
| `account_id` | UUID          | FK → Account(id), NOT NULL               | Owning account                     |
| `category_id`| UUID          | FK → Category(id), NOT NULL              | Root or sub-category               |
| `type`       | VARCHAR(7)    | CHECK IN ('income','expense'), NOT NULL  |                                    |
| `amount`     | NUMERIC(15,2) | NOT NULL, CHECK (amount > 0)             | Always positive; sign from `type`  |
| `date`       | DATE          | NOT NULL                                 | User-selected date of transaction  |
| `note`       | TEXT          | NULL allowed                             | Optional free-text description     |
| `created_at` | TIMESTAMPTZ   | NOT NULL, default now()                  |                                    |
| `updated_at` | TIMESTAMPTZ   | NOT NULL, default now()                  | Updated on every PATCH             |

**Validation rules**:
- `amount`: MUST be > 0.00 (enforced at DB via CHECK and at application via Pydantic validator)
- `date`: MUST be a valid calendar date; no future-date restriction
- `note`: max 500 characters
- `type`: exactly 'income' or 'expense'

**Indexes**:
- `(account_id, date DESC)` — primary query pattern for transaction list
- `(category_id)` — for category-level reporting (future)

---

## State Transitions

### Account Balance

```
Account created → current_balance = initial_balance
Transaction added (income) → current_balance += amount
Transaction added (expense) → current_balance -= amount
Transaction edited → current_balance recomputed from scratch (aggregate query)
```

Balance is never stored — always computed. This eliminates any possibility of balance drift.

---

## Database Schema (PostgreSQL DDL summary)

```sql
CREATE TABLE categories (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name       VARCHAR(100) NOT NULL,
    color      VARCHAR(7),
    parent_id  UUID REFERENCES categories(id),
    sort_order SMALLINT NOT NULL DEFAULT 0
);

CREATE TABLE accounts (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name            VARCHAR(100) NOT NULL,
    initial_balance NUMERIC(15,2) NOT NULL DEFAULT 0.00,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE transactions (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    account_id  UUID NOT NULL REFERENCES accounts(id),
    category_id UUID NOT NULL REFERENCES categories(id),
    type        VARCHAR(7) NOT NULL CHECK (type IN ('income','expense')),
    amount      NUMERIC(15,2) NOT NULL CHECK (amount > 0),
    date        DATE NOT NULL,
    note        TEXT,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_transactions_account_date ON transactions (account_id, date DESC);
CREATE INDEX idx_transactions_category     ON transactions (category_id);
```
