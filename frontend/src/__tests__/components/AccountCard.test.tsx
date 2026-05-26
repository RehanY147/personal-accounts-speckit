import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi } from 'vitest'
import { MemoryRouter } from 'react-router-dom'
import { ThemeProvider } from '@mui/material/styles'
import AccountCard from '../../components/accounts/AccountCard'
import theme from '../../theme/theme'
import type { Account } from '../../types/account'

const mockNavigate = vi.fn()
vi.mock('react-router-dom', async () => {
  const actual = await vi.importActual('react-router-dom')
  return { ...actual, useNavigate: () => mockNavigate }
})

function renderCard(account: Account) {
  return render(
    <MemoryRouter>
      <ThemeProvider theme={theme}>
        <AccountCard account={account} />
      </ThemeProvider>
    </MemoryRouter>,
  )
}

const baseAccount: Account = {
  id: 'acc-1',
  name: 'Checking',
  initialBalance: 1000,
  currentBalance: 1500,
  createdAt: '2026-05-26T00:00:00Z',
}

describe('AccountCard', () => {
  it('renders account name', () => {
    renderCard(baseAccount)
    expect(screen.getByText('Checking')).toBeInTheDocument()
  })

  it('renders current balance formatted as currency', () => {
    renderCard(baseAccount)
    expect(screen.getByText('$1,500.00')).toBeInTheDocument()
  })

  it('renders opening balance as chip', () => {
    renderCard(baseAccount)
    expect(screen.getByText(/Opening:.*\$1,000\.00/)).toBeInTheDocument()
  })

  it('navigates to transactions page on click', async () => {
    renderCard(baseAccount)
    await userEvent.click(screen.getByRole('button'))
    expect(mockNavigate).toHaveBeenCalledWith('/accounts/acc-1')
  })

  it('shows negative balance in error color', () => {
    const negativeAccount = { ...baseAccount, currentBalance: -50 }
    renderCard(negativeAccount)
    const balance = screen.getByText('-$50.00')
    expect(balance).toBeInTheDocument()
  })
})
