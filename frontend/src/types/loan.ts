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

export interface LoanDetail extends Loan {
  transactions: LoanTransaction[]
}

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
