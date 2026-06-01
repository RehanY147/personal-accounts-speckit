# Research: Loan Tracking

**Branch**: `003-loan-tracking` | **Date**: 2026-05-26

---

## Decision 1: Loan Balance Computation Strategy

**Decision**: Compute outstanding balance dynamically at query time by aggregating linked transactions. No stored balance column on the `loans` table.

**Rationale**: The spec requires (FR-008, FR-009) that editing or deleting a transaction automatically updates the loan balance with no additional user action. A stored balance requires either: (a) a DB trigger to keep it in sync, or (b) every transaction update/delete path to also update the loan — both add complexity and drift risk. A computed balance is always correct by definition, costs only one SUM query per loan read, and eliminates an entire class of consistency bugs.

**Alternatives considered**:
- Stored balance column with application-level sync: rejected — dual-write creates consistency risk, especially if a transaction is deleted directly through the existing transaction delete endpoint.
- SQLAlchemy `column_property` / `hybrid_property`: useful but adds ORM-layer complexity for a simple aggregation. Repository-level aggregate query is simpler and more testable.

---

## Decision 2: Loan-Transaction Linkage Schema

**Decision**: Add a nullable `loan_id UUID FK → loans.id ON DELETE CASCADE` column to the existing `transactions` table. No junction table.

**Rationale**: A transaction belongs to at most one loan (spec: "A transaction belongs to at most one loan"). A direct FK on the transactions table satisfies this constraint, supports efficient JOIN queries, and avoids an extra table. `ON DELETE CASCADE` ensures atomic loan deletion: when a loan is deleted the DB deletes all linked transactions automatically, keeping account balances correct without application-level coordination.

**Alternatives considered**:
- Junction table `loan_transactions(loan_id, transaction_id)`: unnecessarily complex for a 1:N relationship; would also require application-level cascade on loan delete.
- `ON DELETE SET NULL` (orphan transactions): rejected — the spec explicitly states loans delete their transactions.

---

## Decision 3: Transaction Type Semantics for Loans

**Decision**: Loan disbursements stored as `type=expense` (money leaving the account), repayments stored as `type=income` (money returning). Outstanding balance = SUM(disbursement amounts) − SUM(repayment amounts).

**Rationale**: Consistent with existing balance formula and the transfer feature (`type=expense` for outgoing, `type=income` for incoming). The account balance automatically reflects loan activity without special-casing — a disbursement reduces the account balance (expense), a repayment restores it (income). No changes to the balance calculation logic in `AccountRepository`.

**Alternatives considered**:
- Separate loan-specific transaction types: would require updating balance formula, category constraints, and all type-discriminator logic throughout the codebase — significant churn for no gain.

---

## Decision 4: Loan API Shape

**Decision**: Dedicated `/api/v1/loans` resource with nested sub-resources `/loans/{id}/disbursements` and `/loans/{id}/repayments`. Loan list and detail endpoints return a computed `outstanding_balance` field.

**Rationale**: Clean REST resource separation. Disbursements and repayments have distinct business meaning (different transaction types, different UI flows) so they are modelled as distinct sub-resources rather than a generic "update" endpoint. This makes the API intent explicit and the frontend logic easier to follow.

**Alternatives considered**:
- Reusing the existing `POST /accounts/{id}/transactions` with a `loan_id` parameter: would work but conflates loan management with general transaction creation, blurs the loan workflow, and requires the frontend to assemble the right transaction type.

---

## Decision 5: Loan Detail Presentation

**Decision**: Loan detail shown in an expandable section or modal on the Loans page. No separate `/loans/:id` route. Loans page lists all loans; clicking a loan opens a detail modal with linked transactions and actions (Add Disbursement, Record Repayment, Delete Loan).

**Rationale**: Consistent with the existing pattern (accounts page lists accounts, transaction detail shown in modal). Avoids introducing a new route/page for what is essentially a list-detail pattern already established in the UI. Simpler routing, fewer components.

**Alternatives considered**:
- Dedicated `/loans/:id` page: overkill for the volume of information involved; adds route complexity.

---

## Decision 6: loan_id Exposure on TransactionRead

**Decision**: Add `loan_id: Optional[UUID]` to the `TransactionRead` schema and `loanId: string | null` to the TypeScript `Transaction` interface. This allows the account transaction list to show a visual indicator for loan-linked transactions.

**Rationale**: Without this field, the frontend cannot distinguish loan-linked transactions from regular ones in the account view. The field is nullable so it is backward-compatible with all existing transactions.

---

## Decision 7: Migration Numbering

**Decision**: New migration file `004_add_loans.py`.

**Rationale**: Follows the existing sequential numbering convention (`001_initial_schema`, `002_seed_categories`, `003_add_transfer_peer`). Next number is 004.
