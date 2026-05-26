import ReceiptLongIcon from '@mui/icons-material/ReceiptLong'
import List from '@mui/material/List'
import { useState } from 'react'
import { useTransactions } from '../../hooks/useTransactions'
import type { Transaction } from '../../types/transaction'
import ErrorAlert from '../common/ErrorAlert'
import LoadingSpinner from '../common/LoadingSpinner'
import EmptyState from '../common/EmptyState'
import AddTransactionFab from './AddTransactionFab'
import TransactionFormModal from './TransactionFormModal'
import TransactionRow from './TransactionRow'

interface TransactionListProps {
  accountId: string
}

export default function TransactionList({ accountId }: TransactionListProps) {
  const { data, isLoading, error } = useTransactions(accountId)
  const [modalOpen, setModalOpen] = useState(false)
  const [editingTransaction, setEditingTransaction] = useState<Transaction | null>(null)

  if (isLoading) return <LoadingSpinner />
  if (error) return <ErrorAlert message={(error as { message: string }).message ?? 'Failed to load transactions'} />

  function handleEdit(transaction: Transaction) {
    setEditingTransaction(transaction)
    setModalOpen(true)
  }

  function handleAddClick() {
    setEditingTransaction(null)
    setModalOpen(true)
  }

  function handleModalClose() {
    setModalOpen(false)
    setEditingTransaction(null)
  }

  const transactions = data?.items ?? []

  return (
    <>
      {transactions.length === 0 ? (
        <EmptyState
          icon={<ReceiptLongIcon sx={{ fontSize: 64 }} />}
          title="No transactions yet"
          subtitle="Tap the + button to add your first transaction"
        />
      ) : (
        <List disablePadding>
          {transactions.map((txn) => (
            <TransactionRow key={txn.id} transaction={txn} onEdit={handleEdit} />
          ))}
        </List>
      )}

      <AddTransactionFab onClick={handleAddClick} />

      {editingTransaction ? (
        <TransactionFormModal
          open={modalOpen}
          onClose={handleModalClose}
          mode="edit"
          accountId={accountId}
          transaction={editingTransaction}
        />
      ) : (
        <TransactionFormModal
          open={modalOpen}
          onClose={handleModalClose}
          mode="add"
          accountId={accountId}
        />
      )}
    </>
  )
}
