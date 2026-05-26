# Feature Specification: Personal Expense & Account Manager

**Feature Branch**: `001-expense-account-manager`

**Created**: 2026-05-26

**Status**: Draft

**Input**: User description: "Build a web application that helps me organize my personal expenses,
income and accounts. I can create as many accounts as I want with initial balance. I can add
expenses, income entries. Create a comprehensive list of categories/sub-categories going down up to
2 levels in the category tree. Each category tree should be uniquely color coded. Incomes and
expenses make up the current balance of the account. The UI should have a navigation bar that
allows adding more links in the future and a home page button. The home page should show the
accounts page. You can click an account card to go to that account's transactions page. A hovering
add transaction button should be used to launch a modal form to add transaction details. The
category selection should support tree nesting for categories. Editing the transactions should also
be possible."

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Manage Accounts (Priority: P1)

A user opens the app and sees all their financial accounts on the home page. Each account is
displayed as a card showing the account name and current balance. The user can create a new account
by providing a name and an initial balance. The balance reflects all income and expense transactions
recorded against that account.

**Why this priority**: Accounts are the foundational entity of the app. Nothing else can function
without at least one account.

**Independent Test**: Can be fully tested by creating one or more accounts and verifying cards
appear on the home page with correct balances, including the initial balance with no transactions.

**Acceptance Scenarios**:

1. **Given** the home page is open, **When** no accounts exist, **Then** the page shows an empty
   state prompting the user to create their first account.
2. **Given** the home page is open, **When** accounts exist, **Then** each account is displayed as
   a card with its name and current balance.
3. **Given** the create-account form is submitted with a valid name and initial balance, **When**
   the user confirms, **Then** a new account card appears on the home page with the provided
   initial balance.
4. **Given** an account has transactions, **When** the user views the home page, **Then** the
   account card shows the computed balance (initial balance + income − expenses).

---

### User Story 2 - View & Add Transactions (Priority: P2)

A user clicks an account card to navigate to that account's transaction list. They see all income
and expense entries for the account. A floating action button is always visible and, when clicked,
opens a modal form to add a new transaction (type, amount, date, category, optional note). The
category selector displays a two-level nested tree with color-coded root categories.

**Why this priority**: Transactions are the core value of the app — without them the account
balances are static and meaningless.

**Independent Test**: Can be fully tested by navigating to an account, adding income and expense
transactions via the modal, and verifying they appear in the list and update the account balance.

**Acceptance Scenarios**:

1. **Given** a user clicks an account card, **When** the transactions page loads, **Then** all
   transactions for that account are listed in reverse-chronological order by default.
2. **Given** the transaction list is open, **When** the floating button is clicked, **Then** a
   modal form appears with fields: type (income/expense), amount, date, category, and optional note.
3. **Given** the modal category selector is open, **When** the user browses categories, **Then**
   root categories are displayed with their unique color, and each root category can be expanded to
   reveal up to one level of sub-categories.
4. **Given** the modal is filled with valid data, **When** the user submits, **Then** the
   transaction appears at the top of the list and the account balance updates accordingly.
5. **Given** no transactions exist for an account, **When** the transactions page loads, **Then**
   an empty state is shown prompting the user to add the first transaction.

---

### User Story 3 - Edit Transactions (Priority: P3)

A user can select an existing transaction from the list and edit its details (type, amount, date,
category, note). Changes are saved and immediately reflected in the transaction list and the
account balance.

**Why this priority**: Editing corrects mistakes and updates outdated entries, but the app is still
functional for new data capture without it.

**Independent Test**: Can be fully tested by adding a transaction, editing one of its fields, and
verifying the updated values appear in the list and the account balance is recalculated.

**Acceptance Scenarios**:

1. **Given** a transaction exists in the list, **When** the user taps/clicks on it, **Then** an
   edit modal pre-populated with the existing values is shown.
2. **Given** the edit modal is open, **When** the user changes the amount and saves, **Then** the
   transaction shows the new amount and the account balance is recalculated.
3. **Given** the edit modal is open, **When** the user changes the category, **Then** the new
   category (with its color) is reflected on the transaction row after saving.
4. **Given** the edit modal is open, **When** the user cancels without saving, **Then** no changes
   are applied.

---

### Edge Cases

- What happens when the user enters a negative amount or zero as a transaction amount?
  → The form MUST reject values ≤ 0 with an inline validation message.
- What happens if the computed account balance goes negative (more expenses than income + initial)?
  → Display the negative balance clearly (e.g., red text); this is a valid state and MUST not be
  blocked.
- What happens when a sub-category is selected in the modal but the parent root category is later
  deleted?
  → Existing transactions MUST retain their category label; deletion of built-in categories is not
  supported (categories are predefined and read-only).
- What happens if the user navigates away while the modal is open?
  → The modal closes without saving and the in-progress entry is discarded.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST allow users to create unlimited financial accounts, each with a name and
  an initial balance.
- **FR-002**: System MUST display all accounts as cards on the home page, showing account name and
  current balance.
- **FR-003**: System MUST compute each account's current balance as: initial balance + sum of all
  income transactions − sum of all expense transactions for that account.
- **FR-004**: System MUST allow users to add transactions of type income or expense to any account,
  with fields: amount (positive decimal), date, category, and an optional free-text note.
- **FR-005**: System MUST display a two-level category tree (root categories with optional
  sub-categories) for category selection in the transaction form.
- **FR-006**: System MUST assign a unique color to each root category; all sub-categories inherit
  their parent's color.
- **FR-007**: System MUST provide a comprehensive predefined set of categories covering at least:
  Housing, Food & Dining, Transportation, Health, Entertainment, Shopping, Personal Care, Education,
  Travel, Finance, Income (with relevant sub-categories for each).
- **FR-008**: System MUST display a floating add-transaction button on the transactions page that
  opens a modal form.
- **FR-009**: System MUST allow users to edit any existing transaction, updating all fields.
- **FR-010**: System MUST update the account balance immediately after a transaction is added or
  edited.
- **FR-011**: System MUST provide a navigation bar with a home page button; the nav bar structure
  MUST support adding more links in future without redesign.
- **FR-012**: System MUST display transactions in reverse-chronological order by default on the
  transactions page.
- **FR-013**: System MUST validate that transaction amounts are positive values greater than zero.
- **FR-014**: System MUST show empty-state messages when no accounts or no transactions exist.

### Key Entities

- **Account**: Represents a financial account. Attributes: name, initial balance, computed current
  balance (derived). Relationships: has many Transactions.
- **Transaction**: Represents a single financial event. Attributes: type (income | expense),
  amount, date, note (optional). Relationships: belongs to one Account, belongs to one Category.
- **Category**: Represents a spending/earning classification. Attributes: name, color (root only),
  level (root | sub). Relationships: root Category has many sub-Categories; Transaction belongs to
  one Category (root or sub).

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A user can create a new account and have it appear on the home page in under 30
  seconds from initiating the action.
- **SC-002**: A user can add a complete transaction (type, amount, date, category, note) via the
  modal form and see the updated balance in under 60 seconds.
- **SC-003**: Account balance always reflects 100% of recorded transactions with zero calculation
  errors.
- **SC-004**: All category trees and their colors are visible and selectable within the modal
  without horizontal scrolling on a standard desktop viewport (1280px+).
- **SC-005**: A user can edit an existing transaction and see the corrected balance within 30
  seconds of initiating the edit.
- **SC-006**: The application renders correctly and is fully usable on modern desktop browsers
  (Chrome, Firefox, Edge — latest two versions).
- **SC-007**: Navigation to any page is achievable in two clicks or fewer from the home page.

---

## Assumptions

- The application is a single-user personal finance tool; multi-user, sharing, and authentication
  are out of scope for this version.
- Data is persisted locally in the browser (local storage or IndexedDB); no backend server or cloud
  sync is required for this version.
- Categories are predefined by the system and are not user-editable in this version; the provided
  comprehensive list covers common personal finance use cases.
- Deleting accounts or transactions is out of scope for this version (can be addressed in a future
  iteration).
- Currency is assumed to be a single, unnamed unit (no multi-currency support); the user's locale
  determines number formatting.
- Mobile responsiveness is a nice-to-have but desktop-first layout is the primary target for this
  version.
- The navigation bar will initially contain only the home link; additional links will be added in
  future features without requiring structural changes.
