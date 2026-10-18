export const rupiah = (n: number) => 'Rp ' + new Intl.NumberFormat('id-ID', { maximumFractionDigits: 0 }).format(n)
export const frameImage = (sku: string, i = 0) => `/images/frames/${sku.toLowerCase()}${i ? '-' + (i + 1) : ''}.jpg`
