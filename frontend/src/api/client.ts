const API_BASE = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8020'

interface ApiOptions extends RequestInit {
  unauthenticated?: boolean
}

function getToken(): string | null {
  return localStorage.getItem('auth_token')
}

async function readErrorMessage(response: Response): Promise<string> {
  const fallback = `Request failed with status ${response.status}`
  const contentType = response.headers.get('content-type') ?? ''

  if (contentType.includes('application/json')) {
    try {
      const payload = await response.json() as {
        message?: string
        error?: string
        detail?: string | { message?: string }
      }
      if (typeof payload.message === 'string' && payload.message.trim()) {
        return payload.message
      }
      if (typeof payload.error === 'string' && payload.error.trim()) {
        return payload.error
      }
      if (typeof payload.detail === 'string' && payload.detail.trim()) {
        return payload.detail
      }
      if (payload.detail && typeof payload.detail === 'object' && typeof payload.detail.message === 'string' && payload.detail.message.trim()) {
        return payload.detail.message
      }
    } catch {
      return fallback
    }
  }

  try {
    const text = await response.text()
    if (text.trim()) return text
  } catch {
    // Ignore body read failures and fall back to a generic error.
  }

  return fallback
}

export async function apiFetch(path: string, options: ApiOptions = {}): Promise<Response> {
  const { unauthenticated, headers: customHeaders, ...rest } = options

  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(customHeaders as Record<string, string>),
  }

  if (!unauthenticated) {
    const token = getToken()
    if (token) {
      headers['Authorization'] = `Bearer ${token}`
    }
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...rest,
    headers,
  })

  if (response.status === 401 && !unauthenticated) {
    localStorage.removeItem('auth_token')
    window.location.href = '/login'
  }

  return response
}

export async function jsonFetch<T>(path: string, options: ApiOptions = {}): Promise<T> {
  const response = await apiFetch(path, options)
  if (response.status === 204) return undefined as T
  if (!response.ok) {
    throw new Error(await readErrorMessage(response))
  }
  return response.json() as Promise<T>
}

export { API_BASE }
