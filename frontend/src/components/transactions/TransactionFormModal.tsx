import Button from '@mui/material/Button'
import Dialog from '@mui/material/Dialog'
import DialogActions from '@mui/material/DialogActions'
import DialogContent from '@mui/material/DialogContent'
import DialogTitle from '@mui/material/DialogTitle'
import FormControl from '@mui/material/FormControl'
import FormHelperText from '@mui/material/FormHelperText'
import FormLabel from '@mui/material/FormLabel'
import MenuItem from '@mui/material/MenuItem'
import Select from '@mui/material/Select'
import TextField from '@mui/material/TextField'
import ToggleButton from '@mui/material/ToggleButton'
import ToggleButtonGroup from '@mui/material/ToggleButtonGroup'
import Typography from '@mui/material/Typography'
import { useEffect, useState } from 'react'
import { useAccounts } from '../../hooks/useAccounts'
import { useCreateTransaction, useCreateTransfer, useDeleteTransaction, useUpdateTransaction } from '../../hooks/useTransactions'
import type { ApiError } from '../../services/apiClient'
import type { Transaction, TransactionType } from '../../types/transaction'
import type { Category } from '../../types/category'
import CategoryTreeSelect from './CategoryTreeSelect'

type FormType = TransactionType | 'transfer'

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
  const [type, setType] = useState<FormType>('expense')
  const [amount, setAmount] = useState('')
  const [date, setDate] = useState(new Date().toISOString().split('T')[0])
  const [categoryId, setCategoryId] = useState<string | null>(null)
  const [destinationAccountId, setDestinationAccountId] = useState<string>('')
  const [note, setNote] = useState('')
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [confirmDelete, setConfirmDelete] = useState(false)

  const { data: accounts } = useAccounts()
  const destinationAccounts = (accounts ?? []).filter((a) => a.id !== accountId)

  const createTransaction = useCreateTransaction(accountId)
  const updateTransaction = useUpdateTransaction(accountId)
  const createTransfer = useCreateTransfer(accountId)
  const deleteTransaction = useDeleteTransaction(accountId)
  const isPending =
    createTransaction.isPending ||
    updateTransaction.isPending ||
    createTransfer.isPending ||
    deleteTransaction.isPending

  useEffect(() => {
    if (open && mode === 'edit' && transaction) {
      const isTransfer = transaction.transferPeerId !== null
      setType(isTransfer ? 'transfer' : transaction.type)
      setAmount(String(transaction.amount))
      setDate(transaction.date)
      setCategoryId(isTransfer ? null : transaction.category?.id ?? null)
      setDestinationAccountId(transaction.transferPeerAccountId ?? '')
      setNote(transaction.note ?? '')
    } else if (open && mode === 'add') {
      setType('expense')
      setAmount('')
      setDate(new Date().toISOString().split('T')[0])
      setCategoryId(null)
      setDestinationAccountId('')
      setNote('')
    }
    setErrors({})
    setConfirmDelete(false)
  }, [open, mode, transaction])

  function handleClose() {
    setErrors({})
    setConfirmDelete(false)
    onClose()
  }

  function validate(): boolean {
    const newErrors: Record<string, string> = {}
    const parsedAmount = Number(amount)
    if (!amount || isNaN(parsedAmount) || parsedAmount <= 0) {
      newErrors.amount = 'Amount must be greater than 0'
    }
    if (!date) newErrors.date = 'Date is required'
    if (type === 'transfer') {
      if (!destinationAccountId) newErrors.destination = 'Destination account is required'
    } else {
      if (!categoryId) newErrors.category = 'Category is required'
    }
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
            type: type === 'transfer' ? undefined : type,
            amount: Number(amount),
            date,
            category_id: type === 'transfer' ? undefined : categoryId ?? undefined,
            note: note || undefined,
          },
        })
      } else if (type === 'transfer') {
        await createTransfer.mutateAsync({
          destination_account_id: destinationAccountId,
          amount: Number(amount),
          date,
          note: note || undefined,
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

  async function handleDelete() {
    if (!confirmDelete) {
      setConfirmDelete(true)
      return
    }
    try {
      await deleteTransaction.mutateAsync(transaction!.id)
      handleClose()
    } catch (err) {
      const apiErr = err as ApiError
      setErrors({ submit: apiErr.message ?? 'Failed to delete transaction' })
    }
  }

  function handleCategoryChange(id: string, _cat: Category) {
    setCategoryId(id)
    if (errors.category) setErrors((prev) => ({ ...prev, category: '' }))
  }

  const isTransfer = type === 'transfer'
  const isEditTransfer = mode === 'edit' && transaction?.transferPeerId !== null

  return (
    <Dialog open={open} onClose={handleClose} maxWidth="sm" fullWidth>
      <DialogTitle>{mode === 'edit' ? 'Edit Transaction' : 'Add Transaction'}</DialogTitle>
      <DialogContent sx={{ display: 'flex', flexDirection: 'column', gap: 2.5, pt: '12px !important' }}>
        <FormControl>
          <FormLabel sx={{ mb: 1 }}>Type</FormLabel>
          <ToggleButtonGroup
            value={type}
            exclusive
            onChange={(_e, val) => val && !isEditTransfer && setType(val)}
            size="small"
            fullWidth
            disabled={isEditTransfer}
          >
            <ToggleButton value="expense" color="error" sx={{ flex: 1 }}>
              Expense
            </ToggleButton>
            <ToggleButton value="income" color="success" sx={{ flex: 1 }}>
              Income
            </ToggleButton>
            <ToggleButton value="transfer" color="info" sx={{ flex: 1 }}>
              Transfer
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

        {isTransfer ? (
          <FormControl error={!!errors.destination} fullWidth>
            <FormLabel sx={{ mb: 1 }}>Destination Account *</FormLabel>
            {isEditTransfer ? (
              <Typography variant="body2" sx={{ px: 1, py: 0.5, border: '1px solid', borderColor: 'divider', borderRadius: 1 }}>
                {accounts?.find((a) => a.id === destinationAccountId)?.name ?? 'Unknown account'}
              </Typography>
            ) : destinationAccounts.length === 0 ? (
              <Typography variant="body2" color="text.secondary">
                You need at least two accounts to create a transfer.
              </Typography>
            ) : (
              <Select
                value={destinationAccountId}
                onChange={(e) => {
                  setDestinationAccountId(e.target.value)
                  if (errors.destination) setErrors((prev) => ({ ...prev, destination: '' }))
                }}
                displayEmpty
              >
                <MenuItem value="" disabled>Select destination account</MenuItem>
                {destinationAccounts.map((a) => (
                  <MenuItem key={a.id} value={a.id}>{a.name}</MenuItem>
                ))}
              </Select>
            )}
            {errors.destination && <FormHelperText>{errors.destination}</FormHelperText>}
          </FormControl>
        ) : (
          <FormControl error={!!errors.category}>
            <FormLabel sx={{ mb: 1 }}>Category *</FormLabel>
            <CategoryTreeSelect value={categoryId} onChange={handleCategoryChange} />
            {errors.category && <FormHelperText>{errors.category}</FormHelperText>}
          </FormControl>
        )}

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

        {confirmDelete && (
          <Typography color="error" variant="body2">
            {transaction?.transferPeerId
              ? 'This will delete both sides of the transfer. Confirm?'
              : 'Delete this transaction? This cannot be undone.'}
          </Typography>
        )}
      </DialogContent>
      <DialogActions sx={{ px: 3, pb: 2, justifyContent: 'space-between' }}>
        <div>
          {mode === 'edit' && (
            <Button
              color="error"
              onClick={handleDelete}
              disabled={isPending}
            >
              {confirmDelete ? 'Confirm Delete' : 'Delete'}
            </Button>
          )}
        </div>
        <div style={{ display: 'flex', gap: 8 }}>
          <Button onClick={handleClose} disabled={isPending}>
            Cancel
          </Button>
          <Button variant="contained" onClick={handleSubmit} disabled={isPending}>
            {isPending ? 'Saving...' : mode === 'edit' ? 'Save Changes' : 'Add Transaction'}
          </Button>
        </div>
      </DialogActions>
    </Dialog>
  )
}
