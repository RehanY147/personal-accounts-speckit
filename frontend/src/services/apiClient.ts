import axios from 'axios'

export interface ApiError {
  message: string
  status: number
}

function toCamel(s: string): string {
  return s.replace(/_([a-z])/g, (_, c) => c.toUpperCase())
}

function camelizeKeys(obj: unknown): unknown {
  if (Array.isArray(obj)) return obj.map(camelizeKeys)
  if (obj !== null && typeof obj === 'object') {
    return Object.fromEntries(
      Object.entries(obj as Record<string, unknown>).map(([k, v]) => [toCamel(k), camelizeKeys(v)])
    )
  }
  return obj
}

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
})

apiClient.interceptors.response.use(
  (response) => {
    response.data = camelizeKeys(response.data)
    return response
  },
  (error) => {
    const detail = error.response?.data?.detail
    let message: string
    if (Array.isArray(detail)) {
      message = detail.map((e: { msg?: string }) => e.msg ?? 'Validation error').join(', ')
    } else {
      message = detail ?? error.response?.data?.message ?? error.message ?? 'An unexpected error occurred'
    }
    return Promise.reject({ message, status: error.response?.status ?? 0 } as ApiError)
  },
)

export default apiClient
