export interface Category {
  id: string
  name: string
  color: string | null
  parentId: string | null
  sortOrder: number
  children: Category[]
}
