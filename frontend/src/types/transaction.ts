import type { Category } from './category'

export type TransactionType = 'income' | 'expense'

export interface Transaction {
  id: string
  accountId: string
  type: TransactionType
  amount: number
  date: string
  note: string | null
  category: Category
  createdAt: string
  updatedAt: string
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
