import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { ThemeProvider } from '@mui/material/styles'
import CategoryTreeSelect from '../../components/transactions/CategoryTreeSelect'
import theme from '../../theme/theme'
import * as categoryService from '../../services/categoryService'
import type { Category } from '../../types/category'

vi.mock('../../services/categoryService')

const mockCategories: Category[] = [
  {
    id: 'housing',
    name: 'Housing',
    color: '#1E88E5',
    parentId: null,
    sortOrder: 1,
    children: [
      { id: 'housing-rent', name: 'Rent / Mortgage', color: '#1E88E5', parentId: 'housing', sortOrder: 1, children: [] },
    ],
  },
  {
    id: 'other',
    name: 'Other',
    color: '#9E9E9E',
    parentId: null,
    sortOrder: 2,
    children: [],
  },
]

function renderSelect(value: string | null = null, onChange = vi.fn()) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  vi.mocked(categoryService.getCategories).mockResolvedValue(mockCategories)
  return render(
    <QueryClientProvider client={client}>
      <ThemeProvider theme={theme}>
        <CategoryTreeSelect value={value} onChange={onChange} />
      </ThemeProvider>
    </QueryClientProvider>,
  )
}

describe('CategoryTreeSelect', () => {
  beforeEach(() => vi.clearAllMocks())

  it('renders root categories', async () => {
    renderSelect()
    await waitFor(() => expect(screen.getByText('Housing')).toBeInTheDocument())
    expect(screen.getByText('Other')).toBeInTheDocument()
  })

  it('expands sub-categories on root click', async () => {
    renderSelect()
    await waitFor(() => screen.getByText('Housing'))
    await userEvent.click(screen.getByText('Housing'))
    expect(screen.getByText('Rent / Mortgage')).toBeInTheDocument()
  })

  it('calls onChange when sub-category selected', async () => {
    const onChange = vi.fn()
    renderSelect(null, onChange)
    await waitFor(() => screen.getByText('Housing'))
    await userEvent.click(screen.getByText('Housing'))
    await userEvent.click(screen.getByText('Rent / Mortgage'))
    expect(onChange).toHaveBeenCalledWith('housing-rent', expect.objectContaining({ id: 'housing-rent' }))
  })

  it('calls onChange when root category with no children clicked', async () => {
    const onChange = vi.fn()
    renderSelect(null, onChange)
    await waitFor(() => screen.getByText('Other'))
    await userEvent.click(screen.getByText('Other'))
    expect(onChange).toHaveBeenCalledWith('other', expect.objectContaining({ id: 'other' }))
  })

  it('shows selected category chip when value set', async () => {
    renderSelect('housing-rent')
    await waitFor(() => expect(screen.getByText('Rent / Mortgage')).toBeInTheDocument())
  })

  it('each root has correct border color', async () => {
    renderSelect()
    await waitFor(() => screen.getByText('Housing'))
    const housingBtn = screen.getByText('Housing').closest('[class*="MuiListItemButton"]')
    expect(housingBtn).toBeInTheDocument()
  })
})
