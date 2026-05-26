import apiClient from './apiClient'
import type { Account, CreateAccountRequest } from '../types/account'

export async function getAccounts(): Promise<Account[]> {
  const response = await apiClient.get<Account[]>('/accounts')
  return response.data
}

export async function createAccount(data: CreateAccountRequest): Promise<Account> {
  const response = await apiClient.post<Account>('/accounts', {
    name: data.name,
    initial_balance: data.initial_balance ?? 0,
  })
  return response.data
}

export async function getAccount(id: string): Promise<Account> {
  const response = await apiClient.get<Account>(`/accounts/${id}`)
  return response.data
}
