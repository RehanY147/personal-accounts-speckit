import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { MemoryRouter } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { ThemeProvider } from '@mui/material/styles'
import AccountsPage from '../../pages/AccountsPage'
import theme from '../../theme/theme'
import * as accountService from '../../services/accountService'

vi.mock('../../services/accountService')

function renderPage() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <ThemeProvider theme={theme}>
        <MemoryRouter>
          <AccountsPage />
        </MemoryRouter>
      </ThemeProvider>
    </QueryClientProvider>,
  )
}

describe('AccountsPage', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('shows empty state when no accounts', async () => {
    vi.mocked(accountService.getAccounts).mockResolvedValue([])
    renderPage()
    await waitFor(() => expect(screen.getByText('No accounts yet')).toBeInTheDocument())
  })

  it('renders account cards when accounts exist', async () => {
    vi.mocked(accountService.getAccounts).mockResolvedValue([
      { id: '1', name: 'Savings', initialBalance: 500, currentBalance: 750, createdAt: '' },
    ])
    renderPage()
    await waitFor(() => expect(screen.getByText('Savings')).toBeInTheDocument())
  })

  it('shows create account dialog when Add Account button clicked', async () => {
    vi.mocked(accountService.getAccounts).mockResolvedValue([])
    renderPage()
    await waitFor(() => screen.getByText('Add Account'))
    await userEvent.click(screen.getByText('Add Account'))
    expect(screen.getByText('Create Account')).toBeInTheDocument()
  })
})
