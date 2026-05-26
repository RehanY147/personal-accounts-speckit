import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { MemoryRouter } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { ThemeProvider } from '@mui/material/styles'
import TransactionFormModal from '../../components/transactions/TransactionFormModal'
import theme from '../../theme/theme'
import * as categoryService from '../../services/categoryService'
import * as transactionService from '../../services/transactionService'
import type { Category } from '../../types/category'

vi.mock('../../services/categoryService')
vi.mock('../../services/transactionService')

const mockCategory: Category = {
  id: 'cat-1',
  name: 'Housing',
  color: '#1E88E5',
  parentId: null,
  sortOrder: 1,
  children: [{ id: 'cat-1-1', name: 'Rent', color: '#1E88E5', parentId: 'cat-1', sortOrder: 1, children: [] }],
}

function renderModal(open = true, onClose = vi.fn()) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  vi.mocked(categoryService.getCategories).mockResolvedValue([mockCategory])
  vi.mocked(transactionService.createTransaction).mockResolvedValue({} as any)
  return render(
    <QueryClientProvider client={client}>
      <ThemeProvider theme={theme}>
        <MemoryRouter>
          <TransactionFormModal open={open} onClose={onClose} mode="add" accountId="acc-1" />
        </MemoryRouter>
      </ThemeProvider>
    </QueryClientProvider>,
  )
}

describe('TransactionFormModal (add mode)', () => {
  beforeEach(() => vi.clearAllMocks())

  it('renders add transaction title', () => {
    renderModal()
    expect(screen.getByText('Add Transaction')).toBeInTheDocument()
  })

  it('shows validation error when amount is 0', async () => {
    renderModal()
    const amountInput = screen.getByLabelText(/Amount/i)
    await userEvent.clear(amountInput)
    await userEvent.type(amountInput, '0')
    await userEvent.click(screen.getByText('Add Transaction', { selector: 'button' }))
    await waitFor(() =>
      expect(screen.getByText('Amount must be greater than 0')).toBeInTheDocument(),
    )
  })

  it('shows category required error when no category selected', async () => {
    renderModal()
    const amountInput = screen.getByLabelText(/Amount/i)
    await userEvent.type(amountInput, '50')
    await userEvent.click(screen.getByText('Add Transaction', { selector: 'button' }))
    await waitFor(() => expect(screen.getByText('Category is required')).toBeInTheDocument())
  })

  it('renders category tree with root categories', async () => {
    renderModal()
    await waitFor(() => expect(screen.getByText('Housing')).toBeInTheDocument())
  })
})
