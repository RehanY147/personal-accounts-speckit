import Button from '@mui/material/Button'
import Dialog from '@mui/material/Dialog'
import DialogActions from '@mui/material/DialogActions'
import DialogContent from '@mui/material/DialogContent'
import DialogTitle from '@mui/material/DialogTitle'
import FormControl from '@mui/material/FormControl'
import FormHelperText from '@mui/material/FormHelperText'
import FormLabel from '@mui/material/FormLabel'
import TextField from '@mui/material/TextField'
import ToggleButton from '@mui/material/ToggleButton'
import ToggleButtonGroup from '@mui/material/ToggleButtonGroup'
import Typography from '@mui/material/Typography'
import { useEffect, useState } from 'react'
import { useCreateTransaction, useUpdateTransaction } from '../../hooks/useTransactions'
import type { ApiError } from '../../services/apiClient'
import type { Transaction, TransactionType } from '../../types/transaction'
import type { Category } from '../../types/category'
import CategoryTreeSelect from './CategoryTreeSelect'

interface AddMode {
  mode: 'add'
  accountId: string
  transaction?: undefined
}

interface EditMode {
  mode: 'edit'
  accountId: string
  transaction: Transaction
}

type TransactionFormModalProps = (AddMode | EditMode) & {
  open: boolean
  onClose: () => void
}

export default function TransactionFormModal({ open, onClose, mode, accountId, transaction }: TransactionFormModalProps) {
  const [type, setType] = useState<TransactionType>('expense')
  const [amount, setAmount] = useState('')
  const [date, setDate] = useState(new Date().toISOString().split('T')[0])
  const [categoryId, setCategoryId] = useState<string | null>(null)
  const [note, setNote] = useState('')
  const [errors, setErrors] = useState<Record<string, string>>({})

  const createTransaction = useCreateTransaction(accountId)
  const updateTransaction = useUpdateTransaction(accountId)
  const isPending = createTransaction.isPending || updateTransaction.isPending

  useEffect(() => {
    if (open && mode === 'edit' && transaction) {
      setType(transaction.type)
      setAmount(String(transaction.amount))
      setDate(transaction.date)
      setCategoryId(transaction.category.id)
      setNote(transaction.note ?? '')
    } else if (open && mode === 'add') {
      setType('expense')
      setAmount('')
      setDate(new Date().toISOString().split('T')[0])
      setCategoryId(null)
      setNote('')
    }
    setErrors({})
  }, [open, mode, transaction])

  function handleClose() {
    setErrors({})
    onClose()
  }

  function validate(): boolean {
    const newErrors: Record<string, string> = {}
    const parsedAmount = Number(amount)
    if (!amount || isNaN(parsedAmount) || parsedAmount <= 0) {
      newErrors.amount = 'Amount must be greater than 0'
    }
    if (!date) newErrors.date = 'Date is required'
    if (!categoryId) newErrors.category = 'Category is required'
    if (note.length > 500) newErrors.note = 'Note must be 500 characters or less'
    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  async function handleSubmit() {
    if (!validate()) return
    try {
      if (mode === 'edit' && transaction) {
        await updateTransaction.mutateAsync({
          transactionId: transaction.id,
          data: {
            type,
            amount: Number(amount),
            date,
            category_id: categoryId!,
            note: note || undefined,
          },
        })
      } else {
        await createTransaction.mutateAsync({
          type,
          amount: Number(amount),
          date,
          category_id: categoryId!,
          note: note || undefined,
        })
      }
      handleClose()
    } catch (err) {
      const apiErr = err as ApiError
      setErrors({ submit: apiErr.message ?? 'Failed to save transaction' })
    }
  }

  function handleCategoryChange(id: string, _cat: Category) {
    setCategoryId(id)
    if (errors.category) setErrors((prev) => ({ ...prev, category: '' }))
  }

  return (
    <Dialog open={open} onClose={handleClose} maxWidth="sm" fullWidth>
      <DialogTitle>{mode === 'edit' ? 'Edit Transaction' : 'Add Transaction'}</DialogTitle>
      <DialogContent sx={{ display: 'flex', flexDirection: 'column', gap: 2.5, pt: '12px !important' }}>
        <FormControl>
          <FormLabel sx={{ mb: 1 }}>Type</FormLabel>
          <ToggleButtonGroup
            value={type}
            exclusive
            onChange={(_e, val) => val && setType(val)}
            size="small"
            fullWidth
          >
            <ToggleButton value="expense" color="error" sx={{ flex: 1 }}>
              Expense
            </ToggleButton>
            <ToggleButton value="income" color="success" sx={{ flex: 1 }}>
              Income
            </ToggleButton>
          </ToggleButtonGroup>
        </FormControl>

        <TextField
          label="Amount"
          type="number"
          value={amount}
          onChange={(e) => setAmount(e.target.value)}
          error={!!errors.amount}
          helperText={errors.amount || ' '}
          inputProps={{ min: '0.01', step: '0.01' }}
          required
          fullWidth
        />

        <TextField
          label="Date"
          type="date"
          value={date}
          onChange={(e) => setDate(e.target.value)}
          error={!!errors.date}
          helperText={errors.date || ' '}
          InputLabelProps={{ shrink: true }}
          required
          fullWidth
        />

        <FormControl error={!!errors.category}>
          <FormLabel sx={{ mb: 1 }}>Category *</FormLabel>
          <CategoryTreeSelect value={categoryId} onChange={handleCategoryChange} />
          {errors.category && <FormHelperText>{errors.category}</FormHelperText>}
        </FormControl>

        <TextField
          label="Note (optional)"
          value={note}
          onChange={(e) => setNote(e.target.value)}
          error={!!errors.note}
          helperText={errors.note || `${note.length}/500`}
          multiline
          rows={2}
          fullWidth
          inputProps={{ maxLength: 500 }}
        />

        {errors.submit && (
          <Typography color="error" variant="body2">
            {errors.submit}
          </Typography>
        )}
      </DialogContent>
      <DialogActions sx={{ px: 3, pb: 2 }}>
        <Button onClick={handleClose} disabled={isPending}>
          Cancel
        </Button>
        <Button variant="contained" onClick={handleSubmit} disabled={isPending}>
          {isPending ? 'Saving...' : mode === 'edit' ? 'Save Changes' : 'Add Transaction'}
        </Button>
      </DialogActions>
    </Dialog>
  )
}
