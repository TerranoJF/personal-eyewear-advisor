export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'
/** false = mode data statis (tanpa backend). Atur lewat VITE_USE_API di file .env */
export const USE_API = import.meta.env.VITE_USE_API !== 'false'

export class ApiError extends Error {
  status: number
  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

/** Pembungkus fetch: JSON, header Authorization, dan pesan error yang informatif (FR-14). */
export async function api<T>(path: string, init: RequestInit = {}, token?: string | null): Promise<T> {
  const headers = new Headers(init.headers)
  // FormData (upload file): biarkan peramban mengisi Content-Type + boundary sendiri.
  if (init.body && !(init.body instanceof FormData) && !headers.has('Content-Type')) headers.set('Content-Type', 'application/json')
  if (token) headers.set('Authorization', `Bearer ${token}`)

  let res: Response
  try {
    res = await fetch(`${API_BASE_URL}${path}`, { ...init, headers })
  } catch {
    throw new ApiError(0, `Tidak dapat terhubung ke server (${API_BASE_URL}). Pastikan backend sedang berjalan.`)
  }

  if (!res.ok) {
    // Token kedaluwarsa/ditolak -> main.ts akan logout dan mengarahkan ke halaman login.
    if (res.status === 401 && token && path.startsWith('/api/admin/')) window.dispatchEvent(new Event('pea:unauthorized'))
    const body = await res.json().catch(() => ({}))
    // FastAPI: detail bisa string (HTTPException) atau array (validasi 422)
    const detail = typeof body.detail === 'string' ? body.detail : Array.isArray(body.detail) ? 'Data yang dikirim tidak valid.' : null
    throw new ApiError(res.status, detail ?? `Permintaan gagal (${res.status})`)
  }
  return res.status === 204 ? (undefined as T) : res.json()
}
