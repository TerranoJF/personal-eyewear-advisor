import { computed, reactive, ref } from 'vue'
import { BUDGETS, COLORS, FACE_SHAPES, USAGES, joinLabels, labelOf } from '@/data/categories'
import { recommend } from '@/services/recommend'
import { useFrames } from '@/stores/framesStore'
import type { ColorKey, FaceShape, Preferences, Recommendation, Style, Usage } from '@/types'

export const SAMPLE_MODELS: { key: string; label: string; face: FaceShape; src: string }[] = [
  { key: 'oval', label: 'Model Oval / Lonjong', face: 'oval', src: '/images/models/oval.jpg' },
  { key: 'kotak', label: 'Model Kotak / Persegi', face: 'kotak', src: '/images/models/kotak.jpg' },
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

export function useAdvisor() {
  const { frames } = useFrames()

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

  function setPhoto(url: string) { if (state.photo) URL.revokeObjectURL(state.photo); state.photo = url; state.sample = null }
  function useSample(key: string) {
    const m = SAMPLE_MODELS.find((s) => s.key === key)
    if (!m) return
    if (state.photo) URL.revokeObjectURL(state.photo)
    state.photo = null; state.sample = m.src; state.faceShape = m.face
  }
  function clearPhoto() { if (state.photo) URL.revokeObjectURL(state.photo); state.photo = null; state.sample = null; state.faceShape = null }
  function toggleUsage(u: Usage) {
    const i = state.usages.indexOf(u)
    i >= 0 ? state.usages.splice(i, 1) : state.usages.push(u)
  }

  function calculate() {
    if (!complete.value) return false
    prefs.value = { faceShape: state.faceShape!, usages: [...state.usages], style: state.style!, color: state.color!, budget: state.budget! }
    results.value = recommend(frames.value, prefs.value)
    if (!sessionId.value) sessionId.value = `#EF-${new Date().getFullYear()}-${Math.floor(1000 + Math.random() * 9000)}`
    return true
  }
  function reset() { clearPhoto(); state.usages = []; state.style = null; state.color = null; state.budget = null; results.value = []; prefs.value = null; sessionId.value = '' }

  return { state, results, prefs, sessionId, previewSrc, hasPhoto, photoDone, prefsDone, complete, progress, stepsDone, profile, setPhoto, useSample, clearPhoto, toggleUsage, calculate, reset }
}

import { STYLES } from '@/data/categories'
const STYLE_LIST = STYLES
