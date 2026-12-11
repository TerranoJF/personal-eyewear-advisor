import type { Frame, PartKey, Preferences, Recommendation, Style, ColorKey } from '@/types'
import { BUDGETS, COLORS, FACE_SHAPES, STYLES, USAGES, joinLabels, labelOf } from '@/data/categories'
import { rupiah } from '@/data/format'

// Bobot sesuai SRS: face 30, style 25, usage 20, budget 15, color 10.
// CATATAN: skor dihitung di klien; analisis bentuk wajah otomatis tersedia melalui backend.
// Akan dipindah ke Recommendation Engine di backend.
export const WEIGHTS: Record<PartKey, number> = { face: 30, style: 25, usage: 20, budget: 15, color: 10 }

const STYLE_NEAR: Record<Style, Style[]> = {
  minimalis: ['modern'], modern: ['minimalis', 'bold'], klasik: ['vintage', 'elegan'],
  vintage: ['klasik'], elegan: ['klasik', 'minimalis'], bold: ['modern'],
}
const COLOR_NEAR: Partial<Record<ColorKey, ColorKey[]>> = { tortoise: ['cokelat'], cokelat: ['tortoise'], emas: ['perak'], perak: ['emas'] }

function colorFit(frame: Frame, preferences: Preferences) {
  const options = [
    { color: frame.color, label: frame.colorName },
    ...(frame.variants ?? []).flatMap((variant) => variant.color ? [{ color: variant.color, label: variant.name }] : []),
  ]
  return options
    .map((option) => ({
      ...option,
      score: option.color === preferences.color ? 1 : COLOR_NEAR[preferences.color]?.includes(option.color) ? 0.6 : 0.3,
    }))
    .reduce((best, option) => option.score > best.score ? option : best)
}

export function scoreFrame(f: Frame, p: Preferences): Recommendation {
  const b = BUDGETS[p.budget]
  const face = f.faceShapes.includes(p.faceShape) ? 1 : 0.35
  const style = f.style === p.style ? 1 : STYLE_NEAR[p.style].includes(f.style) ? 0.6 : 0.3
  const hit = p.usages.filter((u) => f.usage.includes(u)).length
  const usage = p.usages.length ? Math.max(0.2, hit / p.usages.length) : 0.5
  const colorMatch = colorFit(f, p)
  const color = colorMatch.score
  let budget = 1
  if (f.price > b.max) budget = Math.max(0, 1 - (f.price - b.max) / b.max)
  else if (f.price < b.min) budget = 0.75

  const parts = { face, style, usage, budget, color }
  const score = Math.round((Object.keys(WEIGHTS) as PartKey[]).reduce((s, k) => s + parts[k] * WEIGHTS[k], 0) * 10) / 10

  const reasons: Recommendation['reasons'] = []
  if (face === 1) reasons.push({ icon: 'face', label: 'Bentuk Wajah', text: `Bentuk ${f.shapeLabel.toLowerCase()} ini seimbang untuk wajah ${labelOf(FACE_SHAPES, p.faceShape).toLowerCase()}.` })
  if (style >= 0.6) reasons.push({ icon: 'ruler', label: 'Gaya', text: `Sesuai preferensi gaya ${labelOf(STYLES, p.style).toLowerCase()} dengan material ${f.material.toLowerCase()}.` })
  if (budget === 1) reasons.push({ icon: 'wallet', label: 'Anggaran', text: 'Tepat berada dalam rentang anggaran pilihan Anda.' })
  if (usage >= 0.5 && reasons.length < 3) reasons.push({ icon: 'sun', label: 'Penggunaan', text: `Cocok untuk aktivitas ${joinLabels(USAGES, f.usage.filter((u) => p.usages.includes(u))).toLowerCase()}.` })
  if (color === 1 && reasons.length < 3) reasons.push({ icon: 'palette', label: 'Warna', text: `Varian ${colorMatch.label.toLowerCase()} sesuai pilihan Anda.` })
  if (!reasons.length) reasons.push({ icon: 'info', label: 'Catatan', text: 'Kecocokan rendah, ditampilkan sebagai pembanding.' })
  return { frame: f, score, parts, reasons: reasons.slice(0, 3) }
}

export function recommend(frames: Frame[], p: Preferences): Recommendation[] {
  return frames.filter((f) => f.status === 'active').map((f) => scoreFrame(f, p)).sort((a, b) => b.score - a.score)
}

/** Rincian per parameter untuk halaman hasil (explainability, NFR-12). */
export function partDetails(r: Recommendation, p: Preferences) {
  const f = r.frame
  const tier = (v: number, hi: string) => (v >= 0.95 ? hi : v >= 0.55 ? 'Cukup Selaras' : 'Kurang Sesuai')
  const pts = (k: PartKey) => Math.round(r.parts[k] * WEIGHTS[k] * 10) / 10
  const b = BUDGETS[p.budget]
  const colorMatch = colorFit(f, p)
  return [
    { key: 'face' as PartKey, n: 1, title: 'Proporsi Wajah', points: pts('face'), ratio: r.parts.face,
      desc: r.parts.face === 1 ? `Bentuk ${f.shapeLabel.toLowerCase()} menyeimbangkan lebar tulang pipi dan garis rahang.` : `Frame ini bukan pilihan utama untuk wajah ${labelOf(FACE_SHAPES, p.faceShape).toLowerCase()}.`,
      meta: `Bentuk: ${labelOf(FACE_SHAPES, p.faceShape)}`, tag: tier(r.parts.face, 'Simetri Optimal') },
    { key: 'style' as PartKey, n: 2, title: 'Keselarasan Gaya', points: pts('style'), ratio: r.parts.style,
      desc: `Gaya ${labelOf(STYLES, f.style).toLowerCase()} dengan material ${f.material.toLowerCase()}.`,
      meta: `Gaya: ${labelOf(STYLES, p.style)}`, tag: tier(r.parts.style, `Tingkat Harmoni ${Math.round(r.parts.style * 100)}%`) },
    { key: 'usage' as PartKey, n: 3, title: 'Kebutuhan Penggunaan', points: pts('usage'), ratio: r.parts.usage,
      desc: `Bobot ${f.weightG} gram dengan ${f.bridgeType.toLowerCase()} untuk pemakaian harian.`,
      meta: `Aktivitas: ${joinLabels(USAGES, p.usages)}`, tag: tier(r.parts.usage, 'Kenyamanan Maksimal') },
    { key: 'budget' as PartKey, n: 4, title: 'Kesesuaian Anggaran', points: pts('budget'), ratio: r.parts.budget,
      desc: r.parts.budget === 1 ? `Harga ${rupiah(f.price)} berada dalam batas anggaran yang Anda tentukan.` : `Harga ${rupiah(f.price)} di luar rentang anggaran ${b.label}.`,
      meta: `Kategori: ${b.name}`, tag: r.parts.budget === 1 ? '100% Sesuai Target' : tier(r.parts.budget, '') },
    { key: 'color' as PartKey, n: 5, title: 'Pilihan Warna', points: pts('color'), ratio: r.parts.color,
      desc: `Varian ${colorMatch.label.toLowerCase()} dibandingkan warna pilihan Anda.`,
      meta: `Warna: ${COLORS.find((c) => c.value === p.color)?.advisorLabel ?? p.color}`, tag: tier(r.parts.color, 'Harmonis') },
  ].map((x) => ({ ...x, weight: WEIGHTS[x.key] }))
}
