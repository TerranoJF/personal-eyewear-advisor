import { computed, ref, watch } from 'vue'
import seed from '@/data/frames.json'
import type { Frame, FrameStatus } from '@/types'

// Data statis + persist ke localStorage supaya CRUD admin bisa dites tanpa backend.
// Tahap integrasi: ganti isi store ini dengan panggilan ke services/api.ts.
const KEY = 'pea_frames_v2'
const fresh = () => structuredClone(seed) as unknown as Frame[]

function load(): Frame[] {
  try {
    const raw = localStorage.getItem(KEY)
    if (raw) return JSON.parse(raw) as Frame[]
  } catch { /* pakai seed */ }
  return fresh()
}

const frames = ref<Frame[]>(load())
watch(frames, (v) => { try { localStorage.setItem(KEY, JSON.stringify(v)) } catch { /* ignore */ } }, { deep: true })

export function useFrames() {
  const publicFrames = computed(() => frames.value.filter((f) => f.status === 'active'))
  const catalog = computed(() => frames.value.filter((f) => f.status === 'active' || f.status === 'inactive'))
  const brands = computed(() => [...new Set(publicFrames.value.map((f) => f.brand))].sort())
  const byStatus = (s: FrameStatus) => frames.value.filter((f) => f.status === s)
  const getById = (id: number) => frames.value.find((f) => f.id === id)

  function add(data: Omit<Frame, 'id'>) {
    const id = Math.max(0, ...frames.value.map((f) => f.id)) + 1
    frames.value.push({ ...data, id })
  }
  function update(id: number, data: Omit<Frame, 'id'>) {
    const i = frames.value.findIndex((f) => f.id === id)
    if (i >= 0) frames.value[i] = { ...data, id }
  }
  function remove(id: number) { frames.value = frames.value.filter((f) => f.id !== id) }
  function setStatus(id: number, status: FrameStatus, note?: string) {
    const f = getById(id)
    if (!f) return
    f.status = status
    if (note !== undefined) f.revisionNote = note
  }
  function reset() { frames.value = fresh() }
  return { frames, publicFrames, catalog, brands, byStatus, getById, add, update, remove, setStatus, reset }
}
