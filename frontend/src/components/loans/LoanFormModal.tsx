import Button from '@mui/material/Button'
import Dialog from '@mui/material/Dialog'
import DialogActions from '@mui/material/DialogActions'
import DialogContent from '@mui/material/DialogContent'
import DialogTitle from '@mui/material/DialogTitle'
import FormControl from '@mui/material/FormControl'
import FormLabel from '@mui/material/FormLabel'
import MenuItem from '@mui/material/MenuItem'
import Select from '@mui/material/Select'
import TextField from '@mui/material/TextField'
import Typography from '@mui/material/Typography'
import { useEffect, useState } from 'react'
import { useAccounts } from '../../hooks/useAccounts'
import { useAddDisbursement, useAddRepayment, useCreateLoan } from '../../hooks/useLoans'
import type { ApiError } from '../../services/apiClient'
import type { Loan } from '../../types/loan'

type LoanFormMode = 'create' | 'disburse' | 'repay'

interface LoanFormModalProps {
  open: boolean
  onClose: () => void
  mode: LoanFormMode
  loan?: Loan
}

export default function LoanFormModal({ open, onClose, mode, loan }: LoanFormModalProps) {
  const [borrowerName, setBorrowerName] = useState('')
  const [accountId, setAccountId] = useState('')
  const [amount, setAmount] = useState('')
  const [date, setDate] = useState(new Date().toISOString().split('T')[0])
  const [note, setNote] = useState('')
  const [errors, setErrors] = useState<Record<string, string>>({})

  const { data: accounts } = useAccounts()
  const createLoan = useCreateLoan()
  const addDisbursement = useAddDisbursement(loan?.id ?? '')
  const addRepayment = useAddRepayment(loan?.id ?? '')

  const isPending = createLoan.isPending || addDisbursement.isPending || addRepayment.isPending

  useEffect(() => {
    if (open) {
      setBorrowerName('')
      setAmount('')
      setDate(new Date().toISOString().split('T')[0])
      setNote('')
      setErrors({})
      if (mode === 'create' && accounts && accounts.length > 0) {
        setAccountId(accounts[0].id)
      }
    }
  }, [open, mode, accounts])

  function validate(): boolean {
    const newErrors: Record<string, string> = {}
    if (mode === 'create' && !borrowerName.trim()) {
      newErrors.borrowerName = 'Borrower name is required'
    }
    if (mode === 'create' && !accountId) {
      newErrors.accountId = 'Account is required'
    }
    const parsedAmount = Number(amount)
    if (!amount || isNaN(parsedAmount) || parsedAmount <= 0) {
      newErrors.amount = 'Amount must be greater than 0'
    }
    if (!date) newErrors.date = 'Date is required'
    if (note.length > 500) newErrors.note = 'Note must be 500 characters or less'
    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  async function handleSubmit() {
    if (!validate()) return
    try {
      if (mode === 'create') {
        await createLoan.mutateAsync({
          borrower_name: borrowerName.trim(),
          account_id: accountId,
          amount: Number(amount),
          date,
          note: note || undefined,
        })
      } else if (mode === 'disburse') {
        await addDisbursement.mutateAsync({
          amount: Number(amount),
          date,
          note: note || undefined,
        })
      } else {
        await addRepayment.mutateAsync({
          amount: Number(amount),
          date,
          note: note || undefined,
        })
      }
      onClose()
    } catch (err) {
      const apiErr = err as ApiError
      setErrors((prev) => ({ ...prev, submit: apiErr.message ?? 'An error occurred' }))
    }
  }

  const titles: Record<LoanFormMode, string> = {
    create: 'New Loan',
    disburse: `Add Disbursement${loan ? ` — ${loan.borrowerName}` : ''}`,
    repay: `Record Repayment${loan ? ` — ${loan.borrowerName}` : ''}`,
  }

  const noAccounts = mode === 'create' && (accounts ?? []).length === 0

  return (
    <Dialog open={open} onClose={onClose} maxWidth="sm" fullWidth>
      <DialogTitle>{titles[mode]}</DialogTitle>
      <DialogContent sx={{ display: 'flex', flexDirection: 'column', gap: 2.5, pt: '12px !important' }}>
        {mode === 'create' && (
          <>
            <TextField
              label="Borrower Name"
              value={borrowerName}
              onChange={(e) => setBorrowerName(e.target.value)}
              error={!!errors.borrowerName}
              helperText={errors.borrowerName || ' '}
              required
              fullWidth
              inputProps={{ maxLength: 255 }}
            />
            {noAccounts ? (
              <Typography variant="body2" color="text.secondary">
                You need at least one account to create a loan.
              </Typography>
            ) : (
              <FormControl fullWidth error={!!errors.accountId}>
                <FormLabel sx={{ mb: 1 }}>Account *</FormLabel>
                <Select
                  value={accountId}
                  onChange={(e) => setAccountId(e.target.value)}
                  displayEmpty
                >
                  <MenuItem value="" disabled>Select account</MenuItem>
                  {(accounts ?? []).map((a) => (
                    <MenuItem key={a.id} value={a.id}>{a.name}</MenuItem>
                  ))}
                </Select>
                {errors.accountId && (
                  <Typography variant="caption" color="error">{errors.accountId}</Typography>
                )}
              </FormControl>
            )}
          </>
        )}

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
        <Button onClick={onClose} disabled={isPending}>Cancel</Button>
        <Button
          variant="contained"
          onClick={handleSubmit}
          disabled={isPending || noAccounts}
        >
          {isPending ? 'Saving...' : mode === 'create' ? 'Create Loan' : mode === 'disburse' ? 'Add Disbursement' : 'Record Repayment'}
        </Button>
      </DialogActions>
    </Dialog>
  )
}
