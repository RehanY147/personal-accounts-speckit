import type { Category } from './category'

export type TransactionType = 'income' | 'expense'

export interface Transaction {
  id: string
  accountId: string
  type: TransactionType
  amount: number
  date: string
  note: string | null
  category: Category | null
  transferPeerId: string | null
  transferPeerAccountId: string | null
  loanId: string | null
  createdAt: string
  updatedAt: string
}

export interface CreateTransferRequest {
  destination_account_id: string
  amount: number
  date: string
  note?: string
}

export interface CreateTransactionRequest {
  type: TransactionType
  amount: number
  date: string
  category_id: string
  note?: string
}

export interface UpdateTransactionRequest {
  type?: TransactionType
  amount?: number
  date?: string
  category_id?: string
  note?: string
}

export interface PaginatedResponse<T> {
  total: number
  items: T[]
}
