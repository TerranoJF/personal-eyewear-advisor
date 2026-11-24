import type { Frame, FrameImage, ImageSlot } from '@/types'

export const rupiah = (n: number) => 'Rp ' + new Intl.NumberFormat('id-ID', { maximumFractionDigits: 0 }).format(n)

/** 4 slot foto per produk, urutan tampil di galeri. Wajib: tampak depan (syarat produk aktif). */
export const IMAGE_SLOTS: { slot: ImageSlot; label: string; required?: boolean }[] = [
  { slot: 'front', label: 'Tampak depan', required: true },
  { slot: 'side', label: 'Samping bridge' },
  { slot: 'worn', label: 'Saat dipakai' },
  { slot: 'detail', label: 'Detail material' },
]
export const slotLabel = (s: ImageSlot) => IMAGE_SLOTS.find((x) => x.slot === s)?.label ?? s

// Mode statis (tanpa backend): foto dicari di public/images/frames/<sku>.jpg, <sku>-2.jpg, <sku>-3.jpg
const staticImage = (sku: string, i: number) => `/images/frames/${sku.toLowerCase()}${i ? '-' + (i + 1) : ''}.jpg`

export interface GalleryItem { slot: ImageSlot; label: string; url: string; thumbUrl: string }

/** Semua foto produk yang ada, berurutan (untuk galeri halaman detail). */
export function frameImages(f: Frame): GalleryItem[] {
  if (f.images) return f.images.map((i: FrameImage) => ({ ...i, label: slotLabel(i.slot) }))
  return (['front', 'side', 'worn'] as ImageSlot[]).map((slot, i) => ({ slot, label: slotLabel(slot), url: staticImage(f.sku, i), thumbUrl: staticImage(f.sku, i) }))
}

/** Foto utama (tampak depan). thumb=true untuk kartu/daftar agar ringan. undefined = belum ada foto. */
export function mainImage(f: Frame, thumb = false): string | undefined {
  if (f.images) {
    const i = f.images.find((x) => x.slot === 'front') ?? f.images[0]
    return i ? (thumb ? i.thumbUrl : i.url) : undefined
  }
  return staticImage(f.sku, 0)
}
