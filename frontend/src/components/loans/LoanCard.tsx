import AddIcon from '@mui/icons-material/Add'
import DeleteIcon from '@mui/icons-material/Delete'
import ListIcon from '@mui/icons-material/List'
import RemoveIcon from '@mui/icons-material/Remove'
import Box from '@mui/material/Box'
import Button from '@mui/material/Button'
import Card from '@mui/material/Card'
import CardActions from '@mui/material/CardActions'
import CardContent from '@mui/material/CardContent'
import Dialog from '@mui/material/Dialog'
import DialogActions from '@mui/material/DialogActions'
import DialogContent from '@mui/material/DialogContent'
import DialogTitle from '@mui/material/DialogTitle'
import Typography from '@mui/material/Typography'
import { useState } from 'react'
import { useDeleteLoan } from '../../hooks/useLoans'
import type { ApiError } from '../../services/apiClient'
import type { Loan } from '../../types/loan'

function formatCurrency(amount: number): string {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(amount)
}

function formatDate(dateStr: string): string {
  return new Date(dateStr).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
}

interface LoanCardProps {
  loan: Loan
  onDisburse: () => void
  onRepay: () => void
  onViewTransactions: () => void
}

export default function LoanCard({ loan, onDisburse, onRepay, onViewTransactions }: LoanCardProps) {
  const [confirmDelete, setConfirmDelete] = useState(false)
  const [deleteError, setDeleteError] = useState('')
  const deleteLoan = useDeleteLoan()

  const balance = loan.outstandingBalance
  const balanceColor = balance <= 0 ? 'success.main' : balance < 100 ? 'warning.main' : 'error.main'

  async function handleDelete() {
    try {
      await deleteLoan.mutateAsync(loan.id)
      setConfirmDelete(false)
    } catch (err) {
      setDeleteError((err as ApiError).message ?? 'Failed to delete loan')
    }
  }

  return (
    <>
      <Card variant="outlined" sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
        <CardContent sx={{ flexGrow: 1 }}>
          <Typography variant="h6" fontWeight={700} gutterBottom>
            {loan.borrowerName}
          </Typography>
          <Typography variant="body2" color="text.secondary" gutterBottom>
            Account: {loan.accountName}
          </Typography>
          <Box sx={{ mt: 1.5 }}>
            <Typography variant="caption" color="text.secondary">
              Outstanding Balance
            </Typography>
            <Typography variant="h5" fontWeight={700} sx={{ color: balanceColor }}>
              {formatCurrency(balance)}
            </Typography>
          </Box>
          <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: 'block' }}>
            Created {formatDate(loan.createdAt)} · {loan.transactionCount} transaction{loan.transactionCount !== 1 ? 's' : ''}
          </Typography>
          {loan.note && (
            <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }} noWrap>
              {loan.note}
            </Typography>
          )}
        </CardContent>
        <CardActions sx={{ flexWrap: 'wrap', gap: 0.5, px: 2, pb: 2 }}>
          <Button size="small" startIcon={<AddIcon />} onClick={onDisburse}>
            Disburse
          </Button>
          <Button size="small" startIcon={<RemoveIcon />} onClick={onRepay}>
            Repayment
          </Button>
          <Button size="small" startIcon={<ListIcon />} onClick={onViewTransactions}>
            Transactions
          </Button>
          <Button
            size="small"
            color="error"
            startIcon={<DeleteIcon />}
            onClick={() => setConfirmDelete(true)}
          >
            Delete
          </Button>
        </CardActions>
      </Card>

      <Dialog open={confirmDelete} onClose={() => setConfirmDelete(false)} maxWidth="xs" fullWidth>
        <DialogTitle>Delete Loan?</DialogTitle>
        <DialogContent>
          <Typography>
            This will permanently delete the loan for <strong>{loan.borrowerName}</strong> and all{' '}
            {loan.transactionCount} linked transaction{loan.transactionCount !== 1 ? 's' : ''}. Account balances will
            be restored.
          </Typography>
          {deleteError && (
            <Typography color="error" variant="body2" sx={{ mt: 1 }}>
              {deleteError}
            </Typography>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setConfirmDelete(false)} disabled={deleteLoan.isPending}>
            Cancel
          </Button>
          <Button color="error" variant="contained" onClick={handleDelete} disabled={deleteLoan.isPending}>
            {deleteLoan.isPending ? 'Deleting...' : 'Delete'}
          </Button>
        </DialogActions>
      </Dialog>
    </>
  )
}
