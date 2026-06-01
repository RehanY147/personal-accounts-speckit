# Feature Specification: Account Transfers

**Feature Branch**: `002-account-transfers`

**Created**: 2026-05-26

**Status**: Draft

**Input**: User description: "I want to add a new type of transaction: Transfer. Where I can choose to add a 'transfer' transaction to an account and then on the transaction model, i'll be asked to pick the destination account instead of categories. Once I submit the model, two linked transactions will be added to both accounts. an income transaction in the destination account and one expense transaction in the source account. The transactions should be linked in the sense that deletion or updating one should automatically update the other and the impact on the account balances."

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Create a Transfer Between Two Accounts (Priority: P1)

A user with at least two accounts wants to record a movement of funds from one account to another. They open a transfer form from any account page, enter the amount, pick a destination account, optionally set a date and note, and submit. The system records a matching debit on the source account and a matching credit on the destination account, and both account balances update immediately.

**Why this priority**: This is the core feature. Without the ability to create a transfer, nothing else in this feature has value.

**Independent Test**: Can be fully tested by creating two accounts, submitting a transfer form, and verifying both account balances change by the correct amount.

**Acceptance Scenarios**:

1. **Given** a user has two accounts (Account A: $1,000, Account B: $200), **When** they create a transfer of $300 from Account A to Account B, **Then** Account A balance becomes $700 and Account B balance becomes $500.
2. **Given** a user opens the transfer form from Account A, **When** they view the destination account selector, **Then** Account A (the source) is excluded from the available destinations.
3. **Given** a user submits a valid transfer, **When** they view either account's transaction list, **Then** both show the linked transfer transaction with the correct type (expense on source, income on destination).
4. **Given** a user submits the transfer form with no destination selected, **When** the form validates, **Then** an error is shown and no transactions are created.
5. **Given** a user submits the transfer form with an amount of zero or negative, **When** the form validates, **Then** an error is shown and no transactions are created.

---

### User Story 2 - Edit a Transfer (Priority: P2)

A user who has already recorded a transfer needs to correct the amount, date, or note. They open one of the linked transfer transactions (from either account's transaction list), edit the desired fields, and save. Both linked transactions are updated simultaneously to stay in sync.

**Why this priority**: Edits are necessary for data accuracy; inconsistent linked transactions would corrupt account balances.

**Independent Test**: Can be fully tested by creating a transfer, editing the amount on one side, and confirming both transactions reflect the new amount and both account balances are recalculated correctly.

**Acceptance Scenarios**:

1. **Given** a transfer exists between Account A and Account B for $300, **When** the user edits the amount to $400 from either account's view, **Then** both linked transactions show $400 and both account balances reflect the updated amount.
2. **Given** a user edits a transfer transaction, **When** the edit form opens, **Then** the destination account field is shown (read-only — source and destination cannot be changed after creation).
3. **Given** a user edits the date or note of a transfer, **When** they save, **Then** both linked transactions reflect the same updated date and note.

---

### User Story 3 - Delete a Transfer (Priority: P3)

A user needs to remove a transfer that was recorded in error. They delete one of the linked transfer transactions from either account's transaction list. The system removes both linked transactions atomically, and both account balances are restored to their pre-transfer state.

**Why this priority**: Deletion cascades are essential for data integrity; orphaned half-transfers would silently corrupt balances.

**Independent Test**: Can be fully tested by creating a transfer, deleting it from one account's list, and confirming neither account shows the transfer and both balances are fully restored.

**Acceptance Scenarios**:

1. **Given** a transfer exists between Account A and Account B, **When** the user deletes the transfer from Account A's transaction list, **Then** both linked transactions are removed and both account balances return to their pre-transfer values.
2. **Given** a user attempts to delete a transfer, **When** a confirmation prompt is shown, **Then** the user must confirm before deletion proceeds.
3. **Given** a transfer is successfully deleted, **When** the user views Account B's transaction list, **Then** the corresponding income transaction is also gone.

---

### Edge Cases

- What happens if the destination account is deleted after a transfer is recorded? The transfer record should remain visible with a note that the destination account no longer exists; balances are unaffected.
- What happens if a user tries to transfer to the same account? The system must prevent self-transfers at form validation.
- What happens if the user has only one account? The transfer option should still be accessible but the form shows a message that at least two accounts are required.
- What happens if a transfer edit fails mid-save (e.g., network error)? Neither transaction should be partially updated; the change is rolled back entirely.
- What happens when a transfer is viewed in a transaction list — how is it visually distinguished from a regular income/expense? Transfer transactions display a distinct "Transfer" label and reference the linked account by name.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The transaction type options MUST include "Transfer" alongside "Income" and "Expense".
- **FR-002**: When "Transfer" type is selected in the transaction form, the category selector MUST be replaced by a destination account selector showing all accounts except the current (source) account.
- **FR-003**: Submitting a transfer MUST atomically create two linked transactions: an expense on the source account and an income on the destination account, both with identical amount, date, and note.
- **FR-004**: The two linked transactions MUST be associated with each other so the system can locate the counterpart from either side.
- **FR-005**: Updating a transfer transaction's amount, date, or note MUST automatically apply the same change to its linked counterpart.
- **FR-006**: The source account and destination account of a transfer MUST NOT be editable after creation; only amount, date, and note may be changed.
- **FR-007**: Deleting a transfer transaction MUST atomically delete both linked transactions (the one being deleted and its counterpart).
- **FR-008**: Account balances MUST accurately reflect all transfer transactions (source account deducted, destination account credited).
- **FR-009**: Transfer transactions MUST be visually distinguishable from regular income/expense transactions in the transaction list, displaying a "Transfer" indicator and the name of the linked account.
- **FR-010**: The transfer form MUST prevent self-transfers (source and destination cannot be the same account).
- **FR-011**: If fewer than two accounts exist, the transfer form MUST show a clear message explaining that another account is needed.
- **FR-012**: Transfer creation, update, and deletion MUST be atomic operations — partial states must never be persisted.

### Key Entities

- **Transfer**: A financial movement between two accounts, represented as a pair of linked transactions. Attributes: amount (positive), date, optional note, source account reference, destination account reference.
- **Linked Transaction Pair**: The two individual transaction records (one expense, one income) that together constitute a transfer. Each record holds a reference to its counterpart.
- **Account Balance**: Derived from initial balance plus all income transactions minus all expense transactions, including those generated by transfers.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A user can complete a transfer between two accounts in under 60 seconds from opening the form to seeing updated balances on both account cards.
- **SC-002**: After any transfer operation (create, edit, delete), both affected account balances update correctly 100% of the time with no manual refresh required.
- **SC-003**: Editing or deleting one side of a transfer always updates or removes the counterpart transaction — zero orphaned transfer records in the system.
- **SC-004**: Transfer transactions are visually distinct from income/expense transactions in the transaction list, allowing users to identify them without opening the record.
- **SC-005**: The system correctly prevents invalid transfers (self-transfer, zero amount, missing destination) and communicates the reason to the user in plain language.

---

## Assumptions

- Users manage their own accounts with no multi-user collaboration; no permission model is needed for transfers.
- Transfer amounts are always positive; the directional meaning (debit vs. credit) is determined by the source/destination relationship.
- The source account and destination account are both existing accounts in the same application instance — cross-instance or external account transfers are out of scope.
- Currency conversion is out of scope; both accounts are assumed to use the same currency.
- The transaction list pagination and filtering for the existing income/expense flow already works and will include transfer transactions without changes to the list rendering structure.
- A "Transfer" entry in the transaction type toggle on the add/edit form is the primary entry point; bulk or imported transfers are out of scope.
