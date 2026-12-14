import { computed, reactive, ref } from 'vue'
import { BUDGETS, COLORS, FACE_SHAPES, USAGES, joinLabels, labelOf } from '@/data/categories'
import { ApiError, USE_API, api } from '@/services/api'
import { analyzeFace } from '@/services/face'
import { consumeFreeUsage, getFreeUsage, type FreeUsage } from '@/services/freeUsage'
import { recommend } from '@/services/recommend'
import { useUserAuth } from '@/services/userAuth'
import { useFrames } from '@/stores/framesStore'
import type { ColorKey, FaceShape, Preferences, Recommendation, Style, Usage } from '@/types'

export const SAMPLE_MODELS: { key: string; label: string; face: FaceShape; src: string }[] = [
  { key: 'oval', label: 'Model Oval', face: 'oval', src: '/images/models/oval%2062.jpeg' },
  { key: 'kotak', label: 'Model Kotak / Persegi', face: 'kotak', src: '/images/models/kotak%2073.jpeg' },
  { key: 'lonjong', label: 'Model Lonjong', face: 'lonjong', src: '/images/models/lonjong%2093.jpeg' },
]

// State level-modul: bertahan saat berpindah halaman (Advisor ⇄ Hasil).
const state = reactive<{
  photo: string | null
  sample: string | null
  faceShape: FaceShape | null
  usages: Usage[]
  style: Style | null
  color: ColorKey | null
  budget: number | null
}>({ photo: null, sample: null, faceShape: null, usages: [], style: null, color: null, budget: null })

const results = ref<Recommendation[]>([])
const prefs = ref<Preferences | null>(null)
const sessionId = ref('')
const error = ref('')
const freeUsage = ref<FreeUsage | null>(null)
const freeUsageLoading = ref(false)
const freeUsageError = ref('')
let serverSessionId = ''

// Hasil analisis bentuk wajah otomatis (backend). 'unavailable' = layanan/model belum siap -> pilih manual.
const face = reactive<{
  status: 'idle' | 'analyzing' | 'done' | 'rejected' | 'unavailable'; auto: boolean; confidence: number; low: boolean
  ambiguous: boolean; runnerUp: FaceShape | null; warnings: string[]; message: string
}>({ status: 'idle', auto: false, confidence: 0, low: false, ambiguous: false, runnerUp: null, warnings: [], message: '' })
let lastFile: File | null = null
let analysisToken = 0 // mengabaikan hasil analisis lama bila foto sudah diganti

export function useAdvisor() {
  const { frames, loadPublic, error: framesError } = useFrames()
  const { isPro } = useUserAuth()

  const previewSrc = computed(() => state.photo ?? state.sample)
  const hasPhoto = computed(() => !!previewSrc.value)
  const photoDone = computed(() => hasPhoto.value && !!state.faceShape)
  const prefsDone = computed(() => !!(state.usages.length && state.style && state.color && state.budget !== null))
  const complete = computed(() => photoDone.value && prefsDone.value)
  const progress = computed(() =>
    (hasPhoto.value ? 25 : 0) + (state.faceShape ? 25 : 0) + (state.usages.length ? 15 : 0) + (state.style ? 10 : 0) + (state.color ? 10 : 0) + (state.budget !== null ? 15 : 0))
  const stepsDone = computed(() => (photoDone.value ? 1 : 0) + (prefsDone.value ? 1 : 0))

  const profile = computed(() => [
    { k: 'Bentuk wajah', v: state.faceShape ? labelOf(FACE_SHAPES.map((s) => ({ value: s.value, label: s.long })), state.faceShape) : '—' },
    { k: 'Gaya', v: state.style ? labelOf(STYLE_LIST, state.style) : '—' },
    { k: 'Penggunaan', v: state.usages.length ? joinLabels(USAGES, state.usages) : '—' },
    { k: 'Warna', v: state.color ? COLORS.find((c) => c.value === state.color)?.advisorLabel ?? '' : '—' },
    { k: 'Anggaran', v: state.budget !== null ? BUDGETS[state.budget].label : '—' },
  ])

  async function refreshFreeUsage(): Promise<boolean> {
    freeUsageLoading.value = true
    freeUsageError.value = ''
    try {
      freeUsage.value = await getFreeUsage()
      return true
    } catch (e) {
      freeUsageError.value = e instanceof Error ? e.message : 'Kuota konsultasi tidak dapat diperiksa.'
      return false
    } finally {
      freeUsageLoading.value = false
    }
  }

  /** Buat sesi anonim di backend bila belum ada (dipakai untuk mencatat hasil analisis & preferensi). */
  async function ensureSession() {
    if (!USE_API || serverSessionId) return
    const res = await api<{ session_id: string }>('/api/sessions', { method: 'POST' })
    serverSessionId = res.session_id
    sessionId.value = `#EF-${new Date().getFullYear()}-${serverSessionId.slice(0, 4).toUpperCase()}`
  }

  function resetFace() { Object.assign(face, { status: 'idle', auto: false, confidence: 0, low: false, ambiguous: false, runnerUp: null, warnings: [], message: '' }); analysisToken++; lastFile = null }

  /** Kirim foto ke backend: pre-check wajah (UC-01) + bentuk wajah. Ditolak (422) -> foto dibuang; layanan mati -> manual. */
  async function analyze(file: File) {
    const token = ++analysisToken
    face.status = 'analyzing'; face.message = ''
    try {
      await ensureSession().catch(() => undefined) // sesi pelengkap, jangan menggagalkan analisis
      const r = await analyzeFace(file, serverSessionId || undefined)
      if (token !== analysisToken) return
      state.faceShape = r.faceShape
      Object.assign(face, { status: 'done', auto: true, confidence: r.confidence, low: r.lowConfidence, ambiguous: r.ambiguous, runnerUp: r.runnerUp, warnings: r.warnings })
    } catch (e) {
      if (token !== analysisToken) return
      if (e instanceof ApiError && e.status >= 400 && e.status < 500) {
        // Foto tidak memenuhi syarat (tidak ada wajah, >1 wajah, ukuran, dst.): minta foto lain
        if (state.photo) URL.revokeObjectURL(state.photo)
        state.photo = null; state.faceShape = null; lastFile = null
        Object.assign(face, { status: 'rejected', auto: false, message: e.message })
      } else {
        Object.assign(face, { status: 'unavailable', auto: false, message: 'Analisis otomatis sedang tidak tersedia. Pilih bentuk wajah secara manual.' })
      }
    }
  }

  function setPhoto(url: string, file?: File) {
    if (state.photo) URL.revokeObjectURL(state.photo)
    state.photo = url; state.sample = null; state.faceShape = null
    resetFace()
    if (USE_API && file) { lastFile = file; void analyze(file) }
  }
  function reanalyze() { if (lastFile) void analyze(lastFile) }
  /** Koreksi manual oleh pengguna (menimpa hasil otomatis). */
  function chooseShape(s: FaceShape) {
    analysisToken++
    state.faceShape = s
    Object.assign(face, { status: 'done', auto: false, confidence: 0, low: false, ambiguous: false, runnerUp: null, warnings: [], message: '' })
  }
  function useSample(key: string) {
    const m = SAMPLE_MODELS.find((s) => s.key === key)
    if (!m) return
    if (state.photo) URL.revokeObjectURL(state.photo)
    state.photo = null; state.sample = m.src; state.faceShape = m.face
    resetFace()
  }
  function clearPhoto() { if (state.photo) URL.revokeObjectURL(state.photo); state.photo = null; state.sample = null; state.faceShape = null; resetFace() }
  function toggleUsage(u: Usage) {
    const i = state.usages.indexOf(u)
    i >= 0 ? state.usages.splice(i, 1) : state.usages.push(u)
  }

  /** Simpan sesi anonim + preferensi ke backend (UC-02). Gagal pun tidak mengganggu hasil. */
  async function syncSession(p: Preferences) {
    if (!USE_API) return
    try {
      await ensureSession()
      const body = JSON.stringify({ face_shape: p.faceShape, usages: p.usages, style: p.style, color: p.color, budget: p.budget })
      await api<void>(`/api/sessions/${serverSessionId}/preferences`, { method: 'PUT', body })
    } catch { /* sesi bersifat pelengkap */ }
  }

  async function calculate() {
    if (!complete.value) return false
    error.value = ''
    if (!isPro.value) {
      if (!await refreshFreeUsage()) {
        error.value = freeUsageError.value
        return false
      }
      if (!freeUsage.value?.remaining) {
        error.value = 'Kuota 2 konsultasi gratis bulan ini sudah habis.'
        return false
      }
    }
    await loadPublic() // pastikan katalog aktif terbaru sudah dimuat
    if (framesError.value) { error.value = framesError.value; return false }
    const nextPrefs: Preferences = { faceShape: state.faceShape!, usages: [...state.usages], style: state.style!, color: state.color!, budget: state.budget! }
    const nextResults = recommend(frames.value, nextPrefs)
    if (!nextResults.length) { error.value = 'Belum ada frame aktif untuk dibuatkan rekomendasi.'; return false }
    if (!isPro.value) {
      try {
        freeUsage.value = await consumeFreeUsage()
      } catch (e) {
        error.value = e instanceof Error ? e.message : 'Kuota konsultasi tidak dapat diperbarui.'
        await refreshFreeUsage()
        return false
      }
    }
    prefs.value = nextPrefs
    results.value = nextResults
    if (!sessionId.value) sessionId.value = `#EF-${new Date().getFullYear()}-${Math.floor(1000 + Math.random() * 9000)}`
    await syncSession(prefs.value)
    return true
  }
  function reset() { clearPhoto(); state.usages = []; state.style = null; state.color = null; state.budget = null; results.value = []; prefs.value = null; sessionId.value = ''; serverSessionId = '' }

  return { state, face, results, prefs, sessionId, error, freeUsage, freeUsageLoading, freeUsageError, isPro, refreshFreeUsage, syncSession, previewSrc, hasPhoto, photoDone, prefsDone, complete, progress, stepsDone, profile, setPhoto, reanalyze, chooseShape, useSample, clearPhoto, toggleUsage, calculate, reset }
}

import { STYLES } from '@/data/categories'
const STYLE_LIST = STYLES
