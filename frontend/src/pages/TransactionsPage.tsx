import ArrowBackIcon from '@mui/icons-material/ArrowBack'
import Box from '@mui/material/Box'
import IconButton from '@mui/material/IconButton'
import Typography from '@mui/material/Typography'
import Skeleton from '@mui/material/Skeleton'
import { useNavigate, useParams } from 'react-router-dom'
import Layout from '../components/layout/Layout'
import TransactionList from '../components/transactions/TransactionList'
import ErrorAlert from '../components/common/ErrorAlert'
import { useAccount } from '../hooks/useAccounts'

function formatCurrency(amount: number): string {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(amount)
}

export default function TransactionsPage() {
  const { accountId } = useParams<{ accountId: string }>()
  const navigate = useNavigate()
  const { data: account, isLoading, error } = useAccount(accountId!)
  const isNegative = account && account.currentBalance < 0

  return (
    <Layout>
      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 3 }}>
        <IconButton onClick={() => navigate('/')} aria-label="back to accounts">
          <ArrowBackIcon />
        </IconButton>
        <Box sx={{ flexGrow: 1 }}>
          {isLoading ? (
            <Skeleton width={200} height={36} />
          ) : error ? (
            <ErrorAlert message="Failed to load account" />
          ) : (
            <>
              <Typography variant="h5" fontWeight={700} component="span">
                {account?.name}
              </Typography>
              <Typography
                variant="h6"
                component="span"
                sx={{ ml: 2, color: isNegative ? 'error.main' : 'success.main', fontWeight: 600 }}
              >
                {account ? formatCurrency(account.currentBalance) : ''}
              </Typography>
            </>
          )}
        </Box>
      </Box>

      {accountId && <TransactionList accountId={accountId} />}
    </Layout>
  )
}
