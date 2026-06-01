import apiClient from './apiClient'
import type { Loan, LoanDetail, CreateLoanRequest, LoanDisbursementRequest, LoanRepaymentRequest } from '../types/loan'

export async function getLoans(): Promise<Loan[]> {
  const response = await apiClient.get<Loan[]>('/loans')
  return response.data
}

export async function getLoanDetail(loanId: string): Promise<LoanDetail> {
  const response = await apiClient.get<LoanDetail>(`/loans/${loanId}`)
  return response.data
}

export async function createLoan(data: CreateLoanRequest): Promise<Loan> {
  const response = await apiClient.post<Loan>('/loans', data)
  return response.data
}

export async function addDisbursement(loanId: string, data: LoanDisbursementRequest): Promise<Loan> {
  const response = await apiClient.post<Loan>(`/loans/${loanId}/disbursements`, data)
  return response.data
}

export async function addRepayment(loanId: string, data: LoanRepaymentRequest): Promise<Loan> {
  const response = await apiClient.post<Loan>(`/loans/${loanId}/repayments`, data)
  return response.data
}

export async function deleteLoan(loanId: string): Promise<void> {
  await apiClient.delete(`/loans/${loanId}`)
}
