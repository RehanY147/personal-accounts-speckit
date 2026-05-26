import AddIcon from '@mui/icons-material/Add'
import Fab from '@mui/material/Fab'
import Tooltip from '@mui/material/Tooltip'

interface AddTransactionFabProps {
  onClick: () => void
}

export default function AddTransactionFab({ onClick }: AddTransactionFabProps) {
  return (
    <Tooltip title="Add transaction">
      <Fab
        color="primary"
        aria-label="add transaction"
        onClick={onClick}
        sx={{
          position: 'fixed',
          bottom: 32,
          right: 32,
          zIndex: 1050,
        }}
      >
        <AddIcon />
      </Fab>
    </Tooltip>
  )
}
