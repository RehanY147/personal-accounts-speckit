import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import {
  addDisbursement,
  addRepayment,
  createLoan,
  deleteLoan,
  getLoanDetail,
  getLoans,
} from '../services/loanService'
import type { CreateLoanRequest, LoanDisbursementRequest, LoanRepaymentRequest } from '../types/loan'

export function useLoans() {
  return useQuery({
    queryKey: ['loans'],
    queryFn: getLoans,
  })
}

export function useLoanDetail(loanId: string) {
  return useQuery({
    queryKey: ['loans', loanId],
    queryFn: () => getLoanDetail(loanId),
    enabled: !!loanId,
  })
}

export function useCreateLoan() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: CreateLoanRequest) => createLoan(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['loans'] })
      queryClient.invalidateQueries({ queryKey: ['accounts'] })
    },
  })
}

export function useAddDisbursement(loanId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: LoanDisbursementRequest) => addDisbursement(loanId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['loans'] })
      queryClient.invalidateQueries({ queryKey: ['accounts'] })
    },
  })
}

export function useAddRepayment(loanId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: LoanRepaymentRequest) => addRepayment(loanId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['loans'] })
      queryClient.invalidateQueries({ queryKey: ['accounts'] })
    },
  })
}

export function useDeleteLoan() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (loanId: string) => deleteLoan(loanId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['loans'] })
      queryClient.invalidateQueries({ queryKey: ['accounts'] })
    },
  })
}
