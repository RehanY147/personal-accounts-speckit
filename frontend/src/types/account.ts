export interface Account {
  id: string
  name: string
  initialBalance: number
  currentBalance: number
  createdAt: string
}

export interface CreateAccountRequest {
  name: string
  initial_balance?: number
}
