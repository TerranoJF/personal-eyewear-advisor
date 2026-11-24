import { computed, ref, watch } from 'vue'
import seed from '@/data/frames.json'
import { ApiError, USE_API, api } from '@/services/api'
import { useAuth } from '@/services/auth'
import { fromApi, toApi } from '@/services/frameApi'
import type { Frame, FrameStatus, ImageSlot } from '@/types'

// Dua mode (diatur VITE_USE_API):
//  - API    : data dari backend FastAPI. Halaman publik memuat produk aktif, panel admin memuat semua status.
//  - statis : data dari frames.json + localStorage (frontend saja, tanpa backend).
type Raw = Record<string, unknown>
const KEY = 'pea_frames_v2'
const fresh = () => structuredClone(seed) as unknown as Frame[]

function loadLocal(): Frame[] {
  try {
    const raw = localStorage.getItem(KEY)
    if (raw) return JSON.parse(raw) as Frame[]
  } catch { /* pakai seed */ }
  return fresh()
}

const frames = ref<Frame[]>(USE_API ? [] : loadLocal())
const loading = ref(false)
const error = ref('')

if (!USE_API) watch(frames, (v) => { try { localStorage.setItem(KEY, JSON.stringify(v)) } catch { /* ignore */ } }, { deep: true })

const adminToken = () => useAuth().token.value

/** Jalankan pemuatan data, simpan status loading/error untuk ditampilkan di halaman. */
async function load(fn: () => Promise<void>) {
  loading.value = true
  error.value = ''
  try { await fn() } catch (e) { error.value = (e as Error).message } finally { loading.value = false }
}

export function useFrames() {
  const publicFrames = computed(() => frames.value.filter((f) => f.status === 'active'))
  const catalog = computed(() => frames.value.filter((f) => f.status === 'active' || f.status === 'inactive'))
  const brands = computed(() => [...new Set(publicFrames.value.map((f) => f.brand))].sort())
  const byStatus = (s: FrameStatus) => frames.value.filter((f) => f.status === s)
  const getById = (id: number) => frames.value.find((f) => f.id === id)

  // ---- Membaca data ----
  const loadPublic = () => USE_API
    ? load(async () => { frames.value = (await api<Raw[]>('/api/frames')).map(fromApi) })
    : Promise.resolve()

  const loadAdmin = () => USE_API
    ? load(async () => { frames.value = (await api<Raw[]>('/api/admin/frames', {}, adminToken())).map(fromApi) })
    : Promise.resolve()

  /** Satu produk aktif (GET /api/frames/{id}). null = tidak ada/nonaktif. Error lain dilempar. */
  async function fetchOne(id: number): Promise<Frame | null> {
    if (!USE_API) { const f = getById(id); return f && f.status === 'active' ? f : null }
    try { return fromApi(await api<Raw>(`/api/frames/${id}`)) }
    catch (e) { if (e instanceof ApiError && e.status === 404) return null; throw e }
  }

  // ---- Mengubah data (khusus admin). Error dilempar agar halaman bisa menampilkannya. ----
  async function add(data: Omit<Frame, 'id'>): Promise<Frame> {
    const created = USE_API
      ? fromApi(await api<Raw>('/api/admin/frames', { method: 'POST', body: JSON.stringify(toApi(data)) }, adminToken()))
      : { ...data, id: Math.max(0, ...frames.value.map((f) => f.id)) + 1 }
    frames.value.push(created)
    return created
  }

  const replace = (next: Frame) => { const i = frames.value.findIndex((f) => f.id === next.id); if (i >= 0) frames.value[i] = next }

  async function update(id: number, data: Omit<Frame, 'id'>) {
    let next: Frame = { ...data, id }
    if (USE_API) next = fromApi(await api<Raw>(`/api/admin/frames/${id}`, { method: 'PUT', body: JSON.stringify(toApi(data)) }, adminToken()))
    replace(next)
  }

  /** Unggah / ganti foto pada satu slot (khusus mode API). Backend yang memvalidasi format, ukuran, dan resolusi. */
  async function uploadImage(id: number, slot: ImageSlot, file: File) {
    const form = new FormData()
    form.append('file', file)
    replace(fromApi(await api<Raw>(`/api/admin/frames/${id}/images/${slot}`, { method: 'POST', body: form }, adminToken())))
  }

  async function removeImage(id: number, slot: ImageSlot) {
    replace(fromApi(await api<Raw>(`/api/admin/frames/${id}/images/${slot}`, { method: 'DELETE' }, adminToken())))
  }

  async function remove(id: number) {
    if (USE_API) await api<void>(`/api/admin/frames/${id}`, { method: 'DELETE' }, adminToken())
    frames.value = frames.value.filter((f) => f.id !== id)
  }

  async function setStatus(id: number, status: FrameStatus, note?: string) {
    if (USE_API) {
      const body = JSON.stringify({ status, revision_note: note })
      replace(fromApi(await api<Raw>(`/api/admin/frames/${id}/status`, { method: 'PATCH', body }, adminToken())))
      return
    }
    const f = getById(id)
    if (!f) return
    f.status = status
    if (note !== undefined) f.revisionNote = note
  }

  /** Reset ke data contoh: hanya masuk akal di mode statis. */
  const canReset = !USE_API
  function reset() { if (canReset) frames.value = fresh() }

  return { frames, loading, error, publicFrames, catalog, brands, byStatus, getById, loadPublic, loadAdmin, fetchOne, add, update, remove, uploadImage, removeImage, setStatus, canReset, reset }
}
