export type FaceShape = 'oval' | 'kotak' | 'bulat' | 'hati'
export type FrameShape = 'round' | 'square' | 'rectangle' | 'cat-eye' | 'aviator' | 'geometric'
export type Style = 'minimalis' | 'klasik' | 'modern' | 'vintage' | 'bold' | 'elegan'
export type Usage = 'harian' | 'kantor' | 'olahraga' | 'mengemudi' | 'layar'
export type ColorKey = 'hitam' | 'tortoise' | 'emas' | 'perak' | 'cokelat' | 'transparan'
export type FrameStatus = 'active' | 'inactive' | 'pending' | 'revision'

export interface Variant { name: string; hex: string }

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
  // data masuk dari optik/brand (UC-10)
  code?: string
  kind?: 'new' | 'update'
  submittedBy?: string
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
