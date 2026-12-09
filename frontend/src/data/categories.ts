import type { ColorKey, FaceShape, FrameShape, Style, Usage } from '@/types'

export const FACE_SHAPES: { value: FaceShape; label: string; long: string }[] = [
  { value: 'oval', label: 'Oval', long: 'Oval' },
  { value: 'lonjong', label: 'Lonjong', long: 'Lonjong' },
  { value: 'kotak', label: 'Kotak', long: 'Kotak / Persegi' },
  { value: 'bulat', label: 'Bulat', long: 'Bulat' },
  { value: 'hati', label: 'Hati', long: 'Hati / Segitiga' },
]

export const STYLES: { value: Style; label: string }[] = [
  { value: 'minimalis', label: 'Minimalis' },
  { value: 'klasik', label: 'Klasik' },
  { value: 'modern', label: 'Modern' },
  { value: 'vintage', label: 'Vintage' },
  { value: 'bold', label: 'Tegas / Bold' },
  { value: 'elegan', label: 'Elegan' },
]
/** Bentuk ilustrasi tiap gaya pada kartu Advisor */
export const STYLE_ART: Record<Style, FrameShape> = {
  minimalis: 'rectangle', klasik: 'round', modern: 'geometric', vintage: 'cat-eye', bold: 'square', elegan: 'aviator',
}

export const USAGES: { value: Usage; label: string; sub: string; icon: string }[] = [
  { value: 'harian', label: 'Harian', sub: 'Santai & Fleksibel', icon: 'sun' },
  { value: 'kantor', label: 'Kantor', sub: 'Formal & Kerja', icon: 'building' },
  { value: 'olahraga', label: 'Olahraga', sub: 'Luar Ruangan', icon: 'dumbbell' },
  { value: 'mengemudi', label: 'Mengemudi', sub: 'Anti Silau', icon: 'car' },
  { value: 'layar', label: 'Membaca', sub: 'Layar & Buku', icon: 'laptop' },
]

export const COLORS: { value: ColorKey; label: string; advisorLabel: string; hex: string }[] = [
  { value: 'hitam', label: 'Hitam', advisorLabel: 'Hitam Pekat', hex: '#1B1B1B' },
  { value: 'tortoise', label: 'Tortoise', advisorLabel: 'Tortoise', hex: '#8A4F24' },
  { value: 'emas', label: 'Emas', advisorLabel: 'Emas Champagne', hex: '#D4B13E' },
  { value: 'perak', label: 'Perak', advisorLabel: 'Perak', hex: '#C4C4C4' },
  { value: 'transparan', label: 'Transparan', advisorLabel: 'Bening / Transparan', hex: '#E4E2DC' },
  { value: 'cokelat', label: 'Cokelat', advisorLabel: 'Cokelat Espresso', hex: '#4A3426' },
]

export const BUDGETS = [
  { name: 'Standar', label: '< Rp300.000', short: '< Rp300k', min: 0, max: 300000 },
  { name: 'Menengah', label: 'Rp300k – 600k', short: 'Rp300k – 600k', min: 300000, max: 600000 },
  { name: 'Premium', label: 'Rp600k – 1.000k', short: 'Rp600k – 1jt', min: 600000, max: 1000000 },
  { name: 'Eksklusif', label: 'Rp1.000k – 2.000k', short: 'Rp1jt – 2jt', min: 1000000, max: 2000000 },
  { name: 'Bespoke', label: '> Rp2.000.000', short: '> Rp2jt', min: 2000000, max: Infinity },
]

export const FRAME_SHAPES: { value: FrameShape; label: string }[] = [
  { value: 'round', label: 'Bulat' }, { value: 'square', label: 'Kotak' }, { value: 'rectangle', label: 'Persegi Panjang' },
  { value: 'cat-eye', label: 'Cat-Eye' }, { value: 'aviator', label: 'Aviator' }, { value: 'geometric', label: 'Geometris' },
]

export const labelOf = (list: { value: string; label: string }[], v: string) => list.find((i) => i.value === v)?.label ?? v
export const colorHex = (c: string) => COLORS.find((x) => x.value === c)?.hex ?? '#8A8579'
export const joinLabels = (list: { value: string; label: string }[], vs: string[]) => vs.map((v) => labelOf(list, v)).join(' & ')
