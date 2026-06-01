import ArrowDownwardIcon from '@mui/icons-material/ArrowDownward'
import ArrowUpwardIcon from '@mui/icons-material/ArrowUpward'
import Box from '@mui/material/Box'
import Button from '@mui/material/Button'
import CircularProgress from '@mui/material/CircularProgress'
import Dialog from '@mui/material/Dialog'
import DialogActions from '@mui/material/DialogActions'
import DialogContent from '@mui/material/DialogContent'
import DialogTitle from '@mui/material/DialogTitle'
import Divider from '@mui/material/Divider'
import List from '@mui/material/List'
import ListItem from '@mui/material/ListItem'
import Typography from '@mui/material/Typography'
import { useLoanDetail } from '../../hooks/useLoans'
import type { LoanTransaction } from '../../types/loan'

function formatCurrency(amount: number): string {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(amount)
}

function formatDate(dateStr: string): string {
  return new Date(dateStr + 'T00:00:00').toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  })
}

interface LoanDetailModalProps {
  loanId: string
  borrowerName: string
  open: boolean
  onClose: () => void
}

function TransactionItem({ tx }: { tx: LoanTransaction }) {
  const isExpense = tx.type === 'expense'
  return (
    <ListItem divider sx={{ py: 1.5 }}>
      <Box sx={{ display: 'flex', alignItems: 'center', width: '100%', gap: 2 }}>
        <Box sx={{ color: isExpense ? 'error.main' : 'success.main', display: 'flex' }}>
          {isExpense ? <ArrowDownwardIcon fontSize="small" /> : <ArrowUpwardIcon fontSize="small" />}
        </Box>
        <Box sx={{ flexGrow: 1 }}>
          <Typography variant="body2" fontWeight={600}>
            {isExpense ? 'Disbursement' : 'Repayment'}
          </Typography>
          <Typography variant="caption" color="text.secondary">
            {formatDate(tx.date)}
          </Typography>
          {tx.note && (
            <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>
              {tx.note}
            </Typography>
          )}
        </Box>
        <Typography
          variant="body2"
          fontWeight={700}
          sx={{ color: isExpense ? 'error.main' : 'success.main', flexShrink: 0 }}
        >
          {isExpense ? '-' : '+'}{formatCurrency(tx.amount)}
        </Typography>
      </Box>
    </ListItem>
  )
}

export default function LoanDetailModal({ loanId, borrowerName, open, onClose }: LoanDetailModalProps) {
  const { data: loan, isLoading, isError } = useLoanDetail(loanId)

  return (
    <Dialog open={open} onClose={onClose} maxWidth="sm" fullWidth>
      <DialogTitle>Transactions — {borrowerName}</DialogTitle>
      <DialogContent sx={{ p: 0 }}>
        {isLoading && (
          <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}>
            <CircularProgress />
          </Box>
        )}
        {isError && (
          <Typography color="error" sx={{ p: 2 }}>
            Failed to load transactions.
          </Typography>
        )}
        {loan && (
          <>
            <Box sx={{ px: 3, py: 2 }}>
              <Typography variant="body2" color="text.secondary">
                Outstanding balance
              </Typography>
              <Typography variant="h5" fontWeight={700}>
                {formatCurrency(loan.outstandingBalance)}
              </Typography>
            </Box>
            <Divider />
            {loan.transactions.length === 0 ? (
              <Typography color="text.secondary" sx={{ p: 3, textAlign: 'center' }}>
                No transactions yet.
              </Typography>
            ) : (
              <List disablePadding>
                {loan.transactions.map((tx) => (
                  <TransactionItem key={tx.id} tx={tx} />
                ))}
              </List>
            )}
          </>
        )}
      </DialogContent>
      <DialogActions sx={{ px: 3, pb: 2 }}>
        <Button onClick={onClose}>Close</Button>
      </DialogActions>
    </Dialog>
  )
}
