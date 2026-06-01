import AddIcon from '@mui/icons-material/Add'
import Box from '@mui/material/Box'
import Fab from '@mui/material/Fab'
import Grid from '@mui/material/Grid'
import Skeleton from '@mui/material/Skeleton'
import Typography from '@mui/material/Typography'
import { useState } from 'react'
import LoanCard from '../components/loans/LoanCard'
import LoanDetailModal from '../components/loans/LoanDetailModal'
import LoanFormModal from '../components/loans/LoanFormModal'
import Layout from '../components/layout/Layout'
import ErrorAlert from '../components/common/ErrorAlert'
import { useLoans } from '../hooks/useLoans'
import type { Loan } from '../types/loan'

type FormState =
  | { open: false }
  | { open: true; mode: 'create'; loan?: undefined }
  | { open: true; mode: 'disburse' | 'repay'; loan: Loan }

export default function LoansPage() {
  const { data: loans, isLoading, isError, error } = useLoans()
  const [formState, setFormState] = useState<FormState>({ open: false })
  const [detailLoan, setDetailLoan] = useState<Loan | null>(null)

  return (
    <Layout>
      <Box sx={{ p: { xs: 2, sm: 3 }, position: 'relative', minHeight: '100vh' }}>
        <Typography variant="h5" fontWeight={700} gutterBottom>
          Loans
        </Typography>

        {isError && <ErrorAlert error={error} />}

        {isLoading && (
          <Grid container spacing={2} sx={{ mt: 1 }}>
            {[1, 2, 3].map((i) => (
              <Grid item xs={12} sm={6} md={4} key={i}>
                <Skeleton variant="rounded" height={180} />
              </Grid>
            ))}
          </Grid>
        )}

        {!isLoading && loans && loans.length === 0 && (
          <Box sx={{ textAlign: 'center', py: 8 }}>
            <Typography color="text.secondary">No loans yet. Click + to add your first loan.</Typography>
          </Box>
        )}

        {loans && loans.length > 0 && (
          <Grid container spacing={2} sx={{ mt: 1 }}>
            {loans.map((loan) => (
              <Grid item xs={12} sm={6} md={4} key={loan.id}>
                <LoanCard
                  loan={loan}
                  onDisburse={() => setFormState({ open: true, mode: 'disburse', loan })}
                  onRepay={() => setFormState({ open: true, mode: 'repay', loan })}
                  onViewTransactions={() => setDetailLoan(loan)}
                />
              </Grid>
            ))}
          </Grid>
        )}

        <Fab
          color="primary"
          aria-label="add loan"
          sx={{ position: 'fixed', bottom: 24, right: 24 }}
          onClick={() => setFormState({ open: true, mode: 'create' })}
        >
          <AddIcon />
        </Fab>

        <LoanFormModal
          open={formState.open}
          onClose={() => setFormState({ open: false })}
          mode={formState.open ? formState.mode : 'create'}
          loan={formState.open && formState.mode !== 'create' ? formState.loan : undefined}
        />

        {detailLoan && (
          <LoanDetailModal
            loanId={detailLoan.id}
            borrowerName={detailLoan.borrowerName}
            open={detailLoan !== null}
            onClose={() => setDetailLoan(null)}
          />
        )}
      </Box>
    </Layout>
  )
}
