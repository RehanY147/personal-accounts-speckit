import ArrowDownwardIcon from '@mui/icons-material/ArrowDownward'
import ArrowUpwardIcon from '@mui/icons-material/ArrowUpward'
import Box from '@mui/material/Box'
import Chip from '@mui/material/Chip'
import ListItem from '@mui/material/ListItem'
import Typography from '@mui/material/Typography'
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
  const isIncome = transaction.type === 'income'
  const color = transaction.category.color ?? '#9E9E9E'

  return (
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
          {isIncome ? <ArrowUpwardIcon /> : <ArrowDownwardIcon />}
        </Box>

        <Box sx={{ flexGrow: 1, minWidth: 0 }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, flexWrap: 'wrap' }}>
            <Chip
              label={transaction.category.name}
              size="small"
              sx={{ backgroundColor: color, color: '#fff', fontWeight: 600, fontSize: '0.7rem' }}
            />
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
  )
}
