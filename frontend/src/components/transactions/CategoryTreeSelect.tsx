import Box from '@mui/material/Box'
import Chip from '@mui/material/Chip'
import Collapse from '@mui/material/Collapse'
import List from '@mui/material/List'
import ListItemButton from '@mui/material/ListItemButton'
import ListItemText from '@mui/material/ListItemText'
import Typography from '@mui/material/Typography'
import ExpandLess from '@mui/icons-material/ExpandLess'
import ExpandMore from '@mui/icons-material/ExpandMore'
import { useState } from 'react'
import { useCategories } from '../../hooks/useCategories'
import type { Category } from '../../types/category'
import LoadingSpinner from '../common/LoadingSpinner'

interface CategoryTreeSelectProps {
  value: string | null
  onChange: (categoryId: string, category: Category) => void
}

export default function CategoryTreeSelect({ value, onChange }: CategoryTreeSelectProps) {
  const { data: categories, isLoading } = useCategories()
  const [expanded, setExpanded] = useState<string | null>(null)

  if (isLoading) return <LoadingSpinner />
  if (!categories) return null

  function handleRootClick(root: Category) {
    if (root.children.length === 0) {
      onChange(root.id, root)
    } else {
      setExpanded((prev) => (prev === root.id ? null : root.id))
    }
  }

  function findSelected(): Category | undefined {
    for (const root of categories ?? []) {
      if (root.id === value) return root
      for (const child of root.children) {
        if (child.id === value) return { ...child, color: root.color }
      }
    }
    return undefined
  }

  const selected = findSelected()

  return (
    <Box>
      {selected && (
        <Box sx={{ mb: 1 }}>
          <Chip
            label={selected.name}
            size="small"
            sx={{
              backgroundColor: selected.color ?? '#9E9E9E',
              color: '#fff',
              fontWeight: 600,
            }}
          />
        </Box>
      )}
      <Box
        sx={{
          border: '1px solid',
          borderColor: 'divider',
          borderRadius: 1,
          maxHeight: 280,
          overflowY: 'auto',
        }}
      >
        <List dense disablePadding>
          {categories.map((root) => (
            <Box key={root.id}>
              <ListItemButton
                onClick={() => handleRootClick(root)}
                selected={value === root.id}
                sx={{ borderLeft: `4px solid ${root.color ?? '#9E9E9E'}` }}
              >
                <ListItemText
                  primary={
                    <Typography variant="body2" fontWeight={600}>
                      {root.name}
                    </Typography>
                  }
                />
                {root.children.length > 0 ? (
                  expanded === root.id ? <ExpandLess /> : <ExpandMore />
                ) : null}
              </ListItemButton>
              {root.children.length > 0 && (
                <Collapse in={expanded === root.id} timeout="auto" unmountOnExit>
                  <List dense disablePadding>
                    {root.children.map((child) => (
                      <ListItemButton
                        key={child.id}
                        selected={value === child.id}
                        onClick={() => onChange(child.id, { ...child, color: root.color })}
                        sx={{ pl: 4, borderLeft: `4px solid ${root.color ?? '#9E9E9E'}` }}
                      >
                        <ListItemText
                          primary={<Typography variant="body2">{child.name}</Typography>}
                        />
                      </ListItemButton>
                    ))}
                  </List>
                </Collapse>
              )}
            </Box>
          ))}
        </List>
      </Box>
    </Box>
  )
}
