import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import {
  createTransaction,
  getTransactions,
  updateTransaction,
} from '../services/transactionService'
import type { CreateTransactionRequest, UpdateTransactionRequest } from '../types/transaction'

export function useTransactions(accountId: string) {
  return useQuery({
    queryKey: ['transactions', accountId],
    queryFn: () => getTransactions(accountId),
    enabled: !!accountId,
  })
}

export function useCreateTransaction(accountId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: CreateTransactionRequest) => createTransaction(accountId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['transactions', accountId] })
      queryClient.invalidateQueries({ queryKey: ['accounts'] })
    },
  })
}

export function useUpdateTransaction(accountId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ transactionId, data }: { transactionId: string; data: UpdateTransactionRequest }) =>
      updateTransaction(accountId, transactionId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['transactions', accountId] })
      queryClient.invalidateQueries({ queryKey: ['accounts'] })
    },
  })
}
