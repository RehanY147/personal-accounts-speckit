import AppBar from '@mui/material/AppBar'
import Box from '@mui/material/Box'
import Button from '@mui/material/Button'
import IconButton from '@mui/material/IconButton'
import Toolbar from '@mui/material/Toolbar'
import Typography from '@mui/material/Typography'
import HomeIcon from '@mui/icons-material/Home'
import { useNavigate } from 'react-router-dom'

export default function NavBar() {
  const navigate = useNavigate()

  return (
    <AppBar position="static" elevation={1}>
      <Toolbar>
        <IconButton color="inherit" onClick={() => navigate('/')} aria-label="home" edge="start">
          <HomeIcon />
        </IconButton>
        <Typography variant="h6" component="div" sx={{ ml: 1, fontWeight: 600 }}>
          Expense Manager
        </Typography>
        <Box sx={{ flexGrow: 1 }} />
        <Button color="inherit" onClick={() => navigate('/loans')}>
          Loans
        </Button>
      </Toolbar>
    </AppBar>
  )
}
