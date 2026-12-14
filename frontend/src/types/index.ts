export type FaceShape = 'oval' | 'lonjong' | 'kotak' | 'bulat' | 'hati'
export type FrameShape = 'round' | 'square' | 'rectangle' | 'cat-eye' | 'aviator' | 'geometric'
export type Style = 'minimalis' | 'klasik' | 'modern' | 'vintage' | 'bold' | 'elegan'
export type Usage = 'harian' | 'kantor' | 'olahraga' | 'mengemudi' | 'layar'
export type ColorKey = 'hitam' | 'tortoise' | 'emas' | 'perak' | 'cokelat' | 'transparan'
export type FrameStatus = 'active' | 'inactive' | 'pending' | 'revision'
export type ImageSlot = 'front' | 'side' | 'worn' | 'detail'

/** Foto produk dari backend. Urutan array = urutan tampil. */
export interface FrameImage { slot: ImageSlot; url: string; thumbUrl: string }

export interface Variant { name: string; hex: string; color?: ColorKey; imageUrl?: string }

export interface Frame {
  id: number
  sku: string
  name: string
  brand: string
  origin: string
  material: string
  subtitle: string
  description: string
  price: number
  oldPrice?: number
  shape: FrameShape
  shapeLabel: string
  style: Style
  usage: Usage[]
  color: ColorKey
  colorName: string
  faceShapes: FaceShape[]
  lensMm: number
  bridgeMm: number
  templeMm: number
  weightG: number
  stock: number
  bridgeType: string
  lensType: string
  status: FrameStatus
  badge?: string
  featured?: boolean
  popularity: number
  purchaseUrl?: string
  variants?: Variant[]
  /** Ada = mode API (foto dari backend, bisa kosong). Tidak ada = mode statis (foto dari public/images). */
  images?: FrameImage[]
  // data masuk dari optik/brand (UC-10)
  code?: string
  kind?: 'new' | 'update'
  submittedBy?: string
  submittedAt?: string
  submittedAgo?: string
  revisionNote?: string
}

export interface Preferences {
  faceShape: FaceShape
  usages: Usage[]
  style: Style
  color: ColorKey
  budget: number
}

export type PartKey = 'face' | 'style' | 'usage' | 'budget' | 'color'

export interface Recommendation {
  frame: Frame
  score: number
  parts: Record<PartKey, number>
  reasons: { icon: string; label: string; text: string }[]
}
