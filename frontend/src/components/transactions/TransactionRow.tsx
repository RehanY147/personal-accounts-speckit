import ArrowDownwardIcon from '@mui/icons-material/ArrowDownward'
import ArrowUpwardIcon from '@mui/icons-material/ArrowUpward'
import SwapHorizIcon from '@mui/icons-material/SwapHoriz'
import Box from '@mui/material/Box'
import Chip from '@mui/material/Chip'
import ListItem from '@mui/material/ListItem'
import Typography from '@mui/material/Typography'
import { useState } from 'react'
import { useAccounts } from '../../hooks/useAccounts'
import { useLoans } from '../../hooks/useLoans'
import LoanDetailModal from '../loans/LoanDetailModal'
import type { Transaction } from '../../types/transaction'

interface TransactionRowProps {
  transaction: Transaction
  onEdit: (transaction: Transaction) => void
}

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

export default function TransactionRow({ transaction, onEdit }: TransactionRowProps) {
  const { data: accounts } = useAccounts()
  const { data: loans } = useLoans()
  const [loanDetailOpen, setLoanDetailOpen] = useState(false)

  const isTransfer = transaction.transferPeerId !== null
  const isLoan = transaction.loanId !== null
  const isIncome = transaction.type === 'income'

  const peerAccountName = isTransfer
    ? (accounts?.find((a) => a.id === transaction.transferPeerAccountId)?.name ?? 'Deleted account')
    : null

  const loanBorrowerName = isLoan
    ? (loans?.find((l) => l.id === transaction.loanId)?.borrowerName ?? 'Deleted loan')
    : null

  const color = isTransfer ? '#757575' : (transaction.category?.color ?? '#9E9E9E')
  const chipLabel = isTransfer
    ? `Transfer ${isIncome ? 'from' : 'to'} ${peerAccountName}`
    : (transaction.category?.name ?? '')

  return (
    <>
    <ListItem
      divider
      onClick={() => onEdit(transaction)}
      sx={{
        cursor: 'pointer',
        '&:hover': { backgroundColor: 'action.hover' },
        py: 1.5,
      }}
    >
      <Box sx={{ display: 'flex', alignItems: 'center', width: '100%', gap: 2 }}>
        <Box sx={{ color: isIncome ? 'success.main' : 'error.main', display: 'flex' }}>
          {isTransfer ? <SwapHorizIcon /> : isIncome ? <ArrowUpwardIcon /> : <ArrowDownwardIcon />}
        </Box>

        <Box sx={{ flexGrow: 1, minWidth: 0 }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, flexWrap: 'wrap' }}>
            <Chip
              label={chipLabel}
              size="small"
              sx={{ backgroundColor: color, color: '#fff', fontWeight: 600, fontSize: '0.7rem' }}
            />
            {isLoan && (
              <Chip
                label={`Loan: ${loanBorrowerName}`}
                size="small"
                color="info"
                variant="outlined"
                onClick={(e) => { e.stopPropagation(); setLoanDetailOpen(true) }}
                sx={{ fontSize: '0.7rem', cursor: 'pointer' }}
              />
            )}
            <Typography variant="caption" color="text.secondary">
              {formatDate(transaction.date)}
            </Typography>
          </Box>
          {transaction.note && (
            <Typography variant="body2" color="text.secondary" noWrap sx={{ mt: 0.25 }}>
              {transaction.note}
            </Typography>
          )}
        </Box>

        <Typography
          variant="body1"
          fontWeight={700}
          sx={{ color: isIncome ? 'success.main' : 'error.main', flexShrink: 0 }}
        >
          {isIncome ? '+' : '-'}{formatCurrency(transaction.amount)}
        </Typography>
      </Box>
    </ListItem>

    {isLoan && transaction.loanId && (
      <LoanDetailModal
        loanId={transaction.loanId}
        borrowerName={loanBorrowerName ?? ''}
        open={loanDetailOpen}
        onClose={() => setLoanDetailOpen(false)}
      />
    )}
  </>
  )
}
