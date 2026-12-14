import { afterEach, describe, expect, it, vi } from 'vitest'
import { api, ApiError } from './api'

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('api', () => {
  it('converts network failures to an actionable ApiError', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new Error('offline')))
    const request = api('/api/frames')

    await expect(request).rejects.toBeInstanceOf(ApiError)
    await expect(request).rejects.toHaveProperty('status', 0)
    await expect(request).rejects.toHaveProperty('message', expect.stringContaining('Pastikan backend sedang berjalan'))
  })

  it('dispatches the unauthorized event for rejected bearer tokens', async () => {
    const dispatchEvent = vi.fn()
    vi.stubGlobal('window', { dispatchEvent })
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({
      ok: false,
      status: 401,
      json: async () => ({ detail: 'Token tidak valid' }),
    }))

    await expect(api('/api/admin/frames', {}, 'expired-token')).rejects.toMatchObject({
      status: 401,
      message: 'Token tidak valid',
    })
    expect(dispatchEvent).toHaveBeenCalledWith(expect.objectContaining({ type: 'pea:unauthorized' }))
  })

  it('does not send user authentication failures to the admin logout handler', async () => {
    const dispatchEvent = vi.fn()
    vi.stubGlobal('window', { dispatchEvent })
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({
      ok: false,
      status: 401,
      json: async () => ({ detail: 'Token tidak valid' }),
    }))

    await expect(api('/api/auth/me', {}, 'expired-user-token')).rejects.toMatchObject({ status: 401 })
    expect(dispatchEvent).not.toHaveBeenCalled()
  })

  it('returns undefined for successful 204 responses', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, status: 204 }))

    await expect(api<void>('/api/sessions/id/preferences', { method: 'PUT' })).resolves.toBeUndefined()
  })
})
