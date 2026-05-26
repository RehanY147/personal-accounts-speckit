import AccountBalanceWalletIcon from '@mui/icons-material/AccountBalanceWallet'
import Card from '@mui/material/Card'
import CardActionArea from '@mui/material/CardActionArea'
import CardContent from '@mui/material/CardContent'
import Chip from '@mui/material/Chip'
import Typography from '@mui/material/Typography'
import { useNavigate } from 'react-router-dom'
import type { Account } from '../../types/account'

interface AccountCardProps {
  account: Account
}

function formatCurrency(amount: number): string {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(amount)
}

export default function AccountCard({ account }: AccountCardProps) {
  const navigate = useNavigate()
  const isNegative = account.currentBalance < 0

  return (
    <Card sx={{ height: '100%' }} elevation={2}>
      <CardActionArea
        onClick={() => navigate(`/accounts/${account.id}`)}
        sx={{ height: '100%' }}
      >
        <CardContent>
          <AccountBalanceWalletIcon color="primary" sx={{ mb: 1 }} />
          <Typography variant="h6" noWrap fontWeight={600}>
            {account.name}
          </Typography>
          <Typography
            variant="h5"
            fontWeight={700}
            sx={{ mt: 1, color: isNegative ? 'error.main' : 'success.main' }}
          >
            {formatCurrency(account.currentBalance)}
          </Typography>
          <Chip
            label={`Opening: ${formatCurrency(account.initialBalance)}`}
            size="small"
            variant="outlined"
            sx={{ mt: 1.5, fontSize: '0.7rem' }}
          />
        </CardContent>
      </CardActionArea>
    </Card>
  )
}
