import { api, USE_API } from '@/services/api'

export interface FreeUsage {
  month: string
  limit: number
  used: number
  remaining: number
}

const VISITOR_ID_KEY = 'pea.freeVisitorId'

function getVisitorId(): string {
  let visitorId = localStorage.getItem(VISITOR_ID_KEY)
  if (!visitorId || !/^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(visitorId)) {
    visitorId = globalThis.crypto.randomUUID()
    localStorage.setItem(VISITOR_ID_KEY, visitorId)
  }
  return visitorId
}

function currentMonth(): string {
  return new Date().toISOString().slice(0, 7)
}

function localUsageKey(visitorId: string): string {
  return `pea.freeUsage.${visitorId}`
}

function readLocalUsage(visitorId: string): FreeUsage {
  const month = currentMonth()
  const key = localUsageKey(visitorId)
  const saved = localStorage.getItem(key)
  let used = 0

  if (saved) {
    const parsed: unknown = JSON.parse(saved)
    if (typeof parsed === 'object' && parsed !== null && 'month' in parsed && 'used' in parsed) {
      const state = parsed as { month: unknown; used: unknown }
      if (state.month === month && typeof state.used === 'number' && Number.isInteger(state.used) && state.used >= 0) {
        used = state.used
      }
    }
  }

  return { month, limit: 2, used, remaining: Math.max(0, 2 - used) }
}

export async function getFreeUsage(): Promise<FreeUsage> {
  const visitorId = getVisitorId()
  if (!USE_API) return readLocalUsage(visitorId)

  return api<FreeUsage>(`/api/free-usage?visitor_id=${encodeURIComponent(visitorId)}`)
}

export async function consumeFreeUsage(): Promise<FreeUsage> {
  const visitorId = getVisitorId()
  if (USE_API) {
    return api<FreeUsage>('/api/free-usage/consume', {
      method: 'POST',
      body: JSON.stringify({ visitor_id: visitorId }),
    })
  }

  const usage = readLocalUsage(visitorId)
  if (!usage.remaining) throw new Error('Kuota 2 konsultasi gratis bulan ini sudah habis.')
  const next = { ...usage, used: usage.used + 1, remaining: usage.remaining - 1 }
  localStorage.setItem(localUsageKey(visitorId), JSON.stringify({ month: next.month, used: next.used }))
  return next
}
