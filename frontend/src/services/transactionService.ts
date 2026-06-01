import apiClient from './apiClient'
import type {
  CreateTransactionRequest,
  CreateTransferRequest,
  PaginatedResponse,
  Transaction,
  UpdateTransactionRequest,
} from '../types/transaction'

export async function getTransactions(
  accountId: string,
  params?: { limit?: number; offset?: number },
): Promise<PaginatedResponse<Transaction>> {
  const response = await apiClient.get<PaginatedResponse<Transaction>>(
    `/accounts/${accountId}/transactions`,
    { params },
  )
  return response.data
}

export async function createTransaction(
  accountId: string,
  data: CreateTransactionRequest,
): Promise<Transaction> {
  const response = await apiClient.post<Transaction>(
    `/accounts/${accountId}/transactions`,
    data,
  )
  return response.data
}

export async function createTransfer(
  accountId: string,
  data: CreateTransferRequest,
): Promise<Transaction> {
  const response = await apiClient.post<Transaction>(
    `/accounts/${accountId}/transfers`,
    data,
  )
  return response.data
}

export async function updateTransaction(
  accountId: string,
  transactionId: string,
  data: UpdateTransactionRequest,
): Promise<Transaction> {
  const response = await apiClient.patch<Transaction>(
    `/accounts/${accountId}/transactions/${transactionId}`,
    data,
  )
  return response.data
}

export async function deleteTransaction(
  accountId: string,
  transactionId: string,
): Promise<void> {
  await apiClient.delete(`/accounts/${accountId}/transactions/${transactionId}`)
}
