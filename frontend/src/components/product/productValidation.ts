import type { Frame } from '@/types'

export type ProductDraft = Omit<Frame, 'id'>

function isHttpUrl(value: string) {
  try {
    const url = new URL(value)
    return (url.protocol === 'http:' || url.protocol === 'https:') && !!url.hostname
  } catch {
    return false
  }
}

export function validateProductDraft(form: ProductDraft): Record<string, string> {
  const errors: Record<string, string> = {}

  if (!form.name.trim()) errors.name = 'Nama wajib diisi.'
  else if (form.name.trim().length > 120) errors.name = 'Nama maksimal 120 karakter.'
  if (!form.brand.trim()) errors.brand = 'Brand wajib diisi.'
  else if (form.brand.trim().length > 80) errors.brand = 'Brand maksimal 80 karakter.'
  if (!form.sku.trim()) errors.sku = 'SKU wajib diisi.'
  else if (form.sku.trim().length > 40) errors.sku = 'SKU maksimal 40 karakter.'

  if (!Number.isInteger(form.price) || form.price <= 0) errors.price = 'Harga harus bilangan bulat lebih dari 0.'
  if (!Number.isInteger(form.stock) || form.stock < 0) errors.stock = 'Stok harus bilangan bulat minimal 0.'
  for (const [key, value] of [['lensMm', form.lensMm], ['bridgeMm', form.bridgeMm], ['templeMm', form.templeMm]] as const) {
    if (!Number.isInteger(value) || value < 0) errors[key] = 'Ukuran harus bilangan bulat minimal 0.'
  }
  if (!Number.isFinite(form.weightG) || form.weightG < 0) errors.weightG = 'Bobot harus berupa angka minimal 0.'

  if (!form.usage.length) errors.usage = 'Pilih minimal satu penggunaan.'
  if (!form.faceShapes.length) errors.faceShapes = 'Pilih minimal satu bentuk wajah.'

  const purchaseUrl = form.purchaseUrl?.trim()
  if (purchaseUrl && !isHttpUrl(purchaseUrl)) errors.purchaseUrl = 'Tautan harus berupa URL http:// atau https:// yang valid.'

  if (form.variants?.some((variant) => !variant.name.trim() || !/^#[0-9A-Fa-f]{6}$/.test(variant.hex))) {
    errors.variants = 'Lengkapi nama dan warna semua varian, atau hapus baris yang kosong.'
  } else if (form.variants?.some((variant) => {
    const imageUrl = variant.imageUrl?.trim()
    return imageUrl && !(isHttpUrl(imageUrl) || (imageUrl.startsWith('/') && !imageUrl.startsWith('//')))
  })) {
    errors.variants = 'URL foto varian harus berupa tautan http(s) atau path lokal yang diawali /.'
  }

  return errors
}
