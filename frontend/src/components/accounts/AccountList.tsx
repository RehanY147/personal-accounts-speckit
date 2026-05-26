import AddCircleOutlineIcon from '@mui/icons-material/AddCircleOutline'
import AccountBalanceIcon from '@mui/icons-material/AccountBalance'
import Button from '@mui/material/Button'
import Grid from '@mui/material/Grid'
import Typography from '@mui/material/Typography'
import Box from '@mui/material/Box'
import { useState } from 'react'
import { useAccounts } from '../../hooks/useAccounts'
import AccountCard from './AccountCard'
import CreateAccountDialog from './CreateAccountDialog'
import ErrorAlert from '../common/ErrorAlert'
import LoadingSpinner from '../common/LoadingSpinner'
import EmptyState from '../common/EmptyState'

export default function AccountList() {
  const { data: accounts, isLoading, error } = useAccounts()
  const [dialogOpen, setDialogOpen] = useState(false)

  if (isLoading) return <LoadingSpinner />
  if (error) return <ErrorAlert message={(error as { message: string }).message ?? 'Failed to load accounts'} />

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4" fontWeight={700}>
          My Accounts
        </Typography>
        <Button
          variant="contained"
          startIcon={<AddCircleOutlineIcon />}
          onClick={() => setDialogOpen(true)}
        >
          Add Account
        </Button>
      </Box>

      {accounts?.length === 0 ? (
        <EmptyState
          icon={<AccountBalanceIcon sx={{ fontSize: 64 }} />}
          title="No accounts yet"
          subtitle="Create your first account to start tracking finances"
        />
      ) : (
        <Grid container spacing={3}>
          {accounts?.map((account) => (
            <Grid key={account.id} item xs={12} sm={6} md={4}>
              <AccountCard account={account} />
            </Grid>
          ))}
        </Grid>
      )}

      <CreateAccountDialog open={dialogOpen} onClose={() => setDialogOpen(false)} />
    </Box>
  )
}
