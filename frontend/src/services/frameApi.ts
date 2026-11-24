import type { Frame, FrameImage, ImageSlot } from '@/types'
import { API_BASE_URL } from './api'

// Backend memakai snake_case (lens_mm), frontend memakai camelCase (lensMm).
// Dua fungsi ini menjadi satu-satunya tempat konversi tersebut.
const toSnake = (k: string) => k.replace(/[A-Z]/g, (m) => '_' + m.toLowerCase())
const toCamel = (k: string) => k.replace(/_([a-z])/g, (_, c: string) => c.toUpperCase())

/** Respons API -> Frame. Nilai null dibuang supaya cocok dengan field opsional (undefined). */
export function fromApi(raw: Record<string, unknown>): Frame {
  const out: Record<string, unknown> = {}
  for (const [k, v] of Object.entries(raw)) if (v !== null) out[toCamel(k)] = v
  // Foto: backend memberi URL relatif (/media/...), tambahkan alamat server agar bisa dimuat dari port frontend.
  const imgs = (raw.images ?? []) as { slot: ImageSlot; url: string; thumb_url: string }[]
  out.images = imgs.map((i): FrameImage => ({ slot: i.slot, url: API_BASE_URL + i.url, thumbUrl: API_BASE_URL + i.thumb_url }))
  return out as unknown as Frame
}

/** Frame -> body request. `id` tidak dikirim (ada di URL). */
export function toApi(frame: Omit<Frame, 'id'> | Frame): Record<string, unknown> {
  const out: Record<string, unknown> = {}
  for (const [k, v] of Object.entries(frame)) if (k !== 'id' && k !== 'images' && v !== undefined) out[toSnake(k)] = v  // foto diunggah lewat endpoint terpisah
  return out
}
