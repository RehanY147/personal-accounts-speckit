import Button from '@mui/material/Button'
import Dialog from '@mui/material/Dialog'
import DialogActions from '@mui/material/DialogActions'
import DialogContent from '@mui/material/DialogContent'
import DialogTitle from '@mui/material/DialogTitle'
import TextField from '@mui/material/TextField'
import { useState } from 'react'
import { useCreateAccount } from '../../hooks/useAccounts'
import type { ApiError } from '../../services/apiClient'

interface CreateAccountDialogProps {
  open: boolean
  onClose: () => void
}

export default function CreateAccountDialog({ open, onClose }: CreateAccountDialogProps) {
  const [name, setName] = useState('')
  const [initialBalance, setInitialBalance] = useState('0')
  const [nameError, setNameError] = useState('')
  const [balanceError, setBalanceError] = useState('')
  const createAccount = useCreateAccount()

  function handleClose() {
    setName('')
    setInitialBalance('0')
    setNameError('')
    setBalanceError('')
    onClose()
  }

  function validate(): boolean {
    let valid = true
    if (!name.trim() || name.trim().length > 100) {
      setNameError('Name is required (max 100 characters)')
      valid = false
    } else {
      setNameError('')
    }
    if (isNaN(Number(initialBalance))) {
      setBalanceError('Must be a valid number')
      valid = false
    } else {
      setBalanceError('')
    }
    return valid
  }

  async function handleSubmit() {
    if (!validate()) return
    try {
      await createAccount.mutateAsync({
        name: name.trim(),
        initial_balance: Number(initialBalance),
      })
      handleClose()
    } catch (err) {
      const apiErr = err as ApiError
      setNameError(apiErr.message ?? 'Failed to create account')
    }
  }

  return (
    <Dialog open={open} onClose={handleClose} maxWidth="sm" fullWidth>
      <DialogTitle>Create Account</DialogTitle>
      <DialogContent sx={{ display: 'flex', flexDirection: 'column', gap: 2, pt: '12px !important' }}>
        <TextField
          label="Account Name"
          value={name}
          onChange={(e) => setName(e.target.value)}
          error={!!nameError}
          helperText={nameError || ' '}
          required
          autoFocus
          fullWidth
          inputProps={{ maxLength: 100 }}
        />
        <TextField
          label="Initial Balance"
          type="number"
          value={initialBalance}
          onChange={(e) => setInitialBalance(e.target.value)}
          error={!!balanceError}
          helperText={balanceError || 'Can be negative for overdraft accounts'}
          fullWidth
          inputProps={{ step: '0.01' }}
        />
      </DialogContent>
      <DialogActions sx={{ px: 3, pb: 2 }}>
        <Button onClick={handleClose} disabled={createAccount.isPending}>
          Cancel
        </Button>
        <Button
          variant="contained"
          onClick={handleSubmit}
          disabled={createAccount.isPending}
        >
          {createAccount.isPending ? 'Creating...' : 'Create'}
        </Button>
      </DialogActions>
    </Dialog>
  )
}
