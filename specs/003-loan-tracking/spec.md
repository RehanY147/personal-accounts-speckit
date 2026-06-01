# Feature Specification: Loan Tracking

**Feature Branch**: `003-loan-tracking`

**Created**: 2026-05-26

**Status**: Draft

**Input**: User description: "I want to add a loans feature. The loans should be managed on a separate page. I should be able to add a text name for the borrower. When I add a loan, I select the account and the amount and the date the loan was given. This should add a transaction to that account on the given date. But loans should be visible separately and transactions should be linkable to a loan. I should be able to manage a loan by either increasing the loan amount (giving more loan in a new transaction) or decreasing the loan amount (some loan was paid back in a new transaction). The loans should be linked to their relevant transactions. A change in the transaction should reflect in the loan amount total"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Create a Loan (Priority: P1)

A user wants to lend money from one of their accounts to a named borrower. They navigate to the Loans page, open a form, enter the borrower's name, select the source account, enter the loan amount and the date it was given. The system records the loan, creates an expense transaction on the selected account for that amount and date, and displays the new loan in the loans list with the correct outstanding balance.

**Why this priority**: Core of the feature — no loan tracking is possible without being able to create loans. Delivers immediate value as soon as implemented.

**Independent Test**: Create a loan for "Alice", account "Checking", $500 on 2026-05-01. Verify the loan appears on the Loans page with outstanding balance $500. Verify the Checking account transaction list has one expense transaction of $500 on 2026-05-01 linked to this loan.

**Acceptance Scenarios**:

1. **Given** at least one account exists, **When** user submits a new loan with borrower "Alice", account "Checking", amount $500, date 2026-05-01, **Then** a loan record is created with outstanding balance $500, an expense transaction of $500 appears on the Checking account, and the loan is visible on the Loans page.
2. **Given** the loan creation form is open, **When** user submits without a borrower name, **Then** the form shows a validation error and no loan is created.
3. **Given** the loan creation form is open, **When** user submits with amount ≤ 0, **Then** the form shows a validation error and no loan is created.
4. **Given** no accounts exist, **When** user opens the loan creation form, **Then** an inline message indicates no accounts are available and the submit button is disabled.

---

### User Story 2 - Disburse Additional Funds to an Existing Loan (Priority: P2)

A user needs to give more money to an existing borrower. They open the loan's detail view or action menu, choose "Add Disbursement", enter the additional amount and date. The system creates a new expense transaction on the loan's account, links it to the loan, and the loan's outstanding balance increases by that amount.

**Why this priority**: Loans are rarely single-event; this makes the feature usable for real multi-tranche lending. Depends on US1 being complete.

**Independent Test**: Starting from a loan with outstanding balance $500, add a disbursement of $200 on 2026-06-01. Verify the loan outstanding balance becomes $700. Verify a new $200 expense transaction appears on the account linked to this loan.

**Acceptance Scenarios**:

1. **Given** an existing loan with outstanding balance $500, **When** user adds a disbursement of $200, **Then** the loan outstanding balance updates to $700 and a new linked transaction of $200 appears.
2. **Given** a disbursement form is open, **When** user submits with amount ≤ 0, **Then** the form shows a validation error.

---

### User Story 3 - Record a Loan Repayment (Priority: P3)

A user receives money back from a borrower. They open the loan's detail/action menu, choose "Record Repayment", enter the amount repaid and the date. The system creates an income transaction on the loan's account, links it to the loan, and the loan's outstanding balance decreases accordingly.

**Why this priority**: Completes the lending lifecycle. Without this, balances can only grow; users cannot track payback progress.

**Independent Test**: Starting from a loan with outstanding balance $700, record a repayment of $300 on 2026-07-01. Verify the loan outstanding balance becomes $400. Verify a new $300 income transaction appears on the account linked to this loan.

**Acceptance Scenarios**:

1. **Given** an existing loan with outstanding balance $700, **When** user records a repayment of $300, **Then** the loan outstanding balance updates to $400 and a new linked income transaction of $300 appears.
2. **Given** a repayment form is open, **When** user submits with amount ≤ 0, **Then** the form shows a validation error.
3. **Given** an existing loan, **When** a repayment amount exceeds the current outstanding balance, **Then** the system accepts it (over-repayment is allowed — outstanding balance may go negative).

---

### User Story 4 - Transaction Edits Reflect in Loan Balance (Priority: P4)

When a user edits the amount of a transaction that is linked to a loan, the loan's outstanding balance recalculates automatically to reflect the new amount. The loan balance is always derived from the sum of its linked transactions, never stored as a static value.

**Why this priority**: Data integrity requirement — ensures the loan balance is always accurate even when historical transactions are corrected. Depends on US1–US3 being usable.

**Independent Test**: Given a loan with one $500 disbursement transaction, edit that transaction to $600. Verify the loan outstanding balance updates to $600 without any additional user action.

**Acceptance Scenarios**:

1. **Given** a loan with outstanding balance $500 (one linked disbursement), **When** user edits the disbursement amount to $600, **Then** the loan outstanding balance updates to $600.
2. **Given** a loan with a disbursement ($500) and a repayment ($200), outstanding balance $300, **When** user edits the repayment to $250, **Then** outstanding balance updates to $250.

---

### Edge Cases

- What happens when a transaction linked to a loan is deleted? The loan balance recalculates without that transaction.
- What happens if all transactions linked to a loan are deleted? The outstanding balance shows $0.
- What happens when the account linked to a loan is deleted? The loan record persists; linked transactions are already gone (cascade); outstanding balance shows $0. Loan is still listed as "Account deleted".
- Can a loan have transactions from multiple accounts? No — all disbursements and repayments for a loan use the same account selected at creation time.
- Can the same transaction be linked to more than one loan? No — a transaction belongs to at most one loan.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST allow users to create a loan with a borrower name (free text), a source account, an initial amount (positive decimal, 2 decimal places), and a date.
- **FR-002**: System MUST create an expense transaction on the selected account when a loan is created, linked to that loan.
- **FR-003**: System MUST display all loans on a dedicated Loans page, separate from the Accounts/Transactions pages.
- **FR-004**: System MUST show each loan's outstanding balance on the Loans page, calculated as the sum of all linked disbursement amounts minus the sum of all linked repayment amounts.
- **FR-005**: System MUST allow users to add a disbursement (expense transaction) to an existing loan, specifying amount and date.
- **FR-006**: System MUST allow users to record a repayment (income transaction) for an existing loan, specifying amount and date.
- **FR-007**: System MUST link each disbursement and repayment transaction to its parent loan.
- **FR-008**: System MUST recalculate the loan outstanding balance whenever a linked transaction's amount is changed.
- **FR-009**: System MUST recalculate the loan outstanding balance whenever a linked transaction is deleted.
- **FR-010**: Users MUST be able to view the list of transactions linked to a loan (loan detail view).
- **FR-011**: On the Loans page, each loan entry MUST show: borrower name, account name, outstanding balance, creation date.
- **FR-012**: System MUST prevent creating a loan with an amount ≤ 0.
- **FR-013**: System MUST prevent creating a loan without a borrower name.
- **FR-014**: System MUST prevent creating a loan if no accounts exist, with an informative message.

### Key Entities

- **Loan**: Represents a lending relationship with a borrower. Attributes: borrower name, associated account, creation date, optional note. Outstanding balance is computed (not stored).
- **Loan Transaction Link**: The association between a loan and one of its transactions. Transactions may be disbursements (expense) or repayments (income). A transaction belongs to at most one loan.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can create a loan and see it reflected on both the Loans page and the account transaction list within one form submission — no manual refresh required.
- **SC-002**: The outstanding balance displayed for each loan is always accurate to the current state of its linked transactions with no user-initiated recalculation step.
- **SC-003**: Users can complete the full loan lifecycle (create → disburse → repay) for a borrower without leaving the Loans page.
- **SC-004**: Users can distinguish loan-linked transactions from regular transactions in an account's transaction list.
- **SC-005**: Editing or deleting any linked transaction immediately updates the loan outstanding balance on the Loans page.

## Assumptions

- All disbursements and repayments for a single loan use the same account that was selected when the loan was created. Cross-account lending is out of scope.
- Optional note field on loan creation follows the same 500-character limit as transaction notes.
- There is no "close" or "settled" status for a loan in v1; a loan with outstanding balance of $0 remains visible.
- Loan transactions appear in the account's regular transaction list with a visual indicator (e.g., label or icon) showing they are linked to a loan.
- Deleting a loan also deletes its linked disbursement and repayment transactions (cascade delete). This is a destructive action requiring confirmation.
- Authentication and multi-user access are out of scope — single-user application.
- Borrower name is plain text with no deduplication; two loans with the same borrower name are treated as separate records.
