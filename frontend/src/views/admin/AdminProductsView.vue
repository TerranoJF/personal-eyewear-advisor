<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'
import AppIcon from '@/components/ui/AppIcon.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseSelect from '@/components/ui/BaseSelect.vue'
import EmptyState from '@/components/ui/EmptyState.vue'
import SmartImage from '@/components/ui/SmartImage.vue'
import ProductFormModal from '@/components/product/ProductFormModal.vue'
import { COLORS, FACE_SHAPES, STYLES, colorHex, joinLabels } from '@/data/categories'
import { mainImage, rupiah } from '@/data/format'
import { USE_API } from '@/services/api'
import { useFrames } from '@/stores/framesStore'
import type { Frame } from '@/types'

const { catalog, byStatus, add, update, remove, setStatus, canReset, reset } = useFrames()
const PER = 10
const q = ref(''); const status = ref(''); const style = ref(''); const brand = ref('')
const page = ref(1)
const editing = ref<Frame | null>(null)
const formOpen = ref(false)
const deleting = ref<Frame | null>(null)
const toast = ref('')
let timer: ReturnType<typeof setTimeout>

const brands = computed(() => [...new Set(catalog.value.map((f) => f.brand))].sort())
const statusOptions = computed(() => [
  { value: '', label: `Semua Status (${catalog.value.length})` },
  { value: 'active', label: 'Aktif' },
  { value: 'inactive', label: 'Nonaktif' },
])
const styleOptions = [{ value: '', label: 'Semua Gaya' }, ...STYLES]
const brandOptions = computed(() => [{ value: '', label: 'Semua Brand' }, ...brands.value.map((value) => ({ value, label: value }))])
const list = computed(() => {
  const s = q.value.trim().toLowerCase()
  return catalog.value.filter((f) => (!s || `${f.name} ${f.brand} ${f.sku}`.toLowerCase().includes(s)) && (!status.value || f.status === status.value) && (!style.value || f.style === style.value) && (!brand.value || f.brand === brand.value))
})
const pages = computed(() => Math.max(1, Math.ceil(list.value.length / PER)))
const rows = computed(() => list.value.slice((page.value - 1) * PER, page.value * PER))
watch([q, status, style, brand], () => (page.value = 1))
watch(pages, (count) => { if (page.value > count) page.value = count })

const stats = computed(() => {
  const total = catalog.value.length
  const act = byStatus('active').length
  return [
    { l: 'Total produk', v: total, i: 'grid', note: `${new Set(catalog.value.map((f) => f.brand)).size} brand terdaftar`, tag: 'Katalog', bar: 'bg-stone' },
    { l: 'Produk aktif', v: act, i: 'store', note: 'Siap tampil di toko online', tag: `${total ? Math.round((act / total) * 1000) / 10 : 0}% Tayang`, bar: 'bg-ink' },
    { l: 'Produk nonaktif', v: byStatus('inactive').length, i: 'eye-off', note: 'Stok habis atau reservasi khusus', tag: 'Draft / Arsip', bar: 'bg-stone' },
    { l: 'Menunggu validasi', v: byStatus('pending').length, i: 'clipboard', note: 'Perlu ditinjau sebelum tampil', tag: 'Perlu Review', bar: 'bg-brown' },
  ]
})
const faceDist = computed(() => FACE_SHAPES.map((s) => { const n = catalog.value.filter((f) => f.faceShapes.includes(s.value)).length; return { label: s.long, n, pct: catalog.value.length ? Math.round((n / catalog.value.length) * 100) : 0 } }))

function notify(m: string) { toast.value = m; clearTimeout(timer); timer = setTimeout(() => (toast.value = ''), 2500) }
function openAdd() { editing.value = null; formOpen.value = true }
function openEdit(f: Frame) { editing.value = f; formOpen.value = true }
// Semua aksi ubah data bersifat async (memanggil API). Jika gagal, tampilkan pesan dan biarkan dialog terbuka.
async function save(d: Omit<Frame, 'id'>) {
  try {
    if (editing.value) { await update(editing.value.id, d); notify('Produk diperbarui'); formOpen.value = false; return }
    const created = await add(d)
    if (USE_API) {
      editing.value = created // modal tetap terbuka (mode ubah) agar foto bisa langsung diunggah
      notify('Produk disimpan sebagai draft. Unggah foto, lalu aktifkan.')
    } else { notify('Produk ditambahkan'); formOpen.value = false }
  } catch (e) { notify((e as Error).message) }
}
async function confirmDelete() {
  if (!deleting.value) return
  try { await remove(deleting.value.id); notify('Produk dihapus') } catch (e) { notify((e as Error).message) }
  deleting.value = null
}
async function toggle(f: Frame) {
  const on = f.status !== 'active'
  try { await setStatus(f.id, on ? 'active' : 'inactive'); notify(on ? 'Produk diaktifkan' : 'Produk dinonaktifkan') } catch (e) { notify((e as Error).message) }
}
function clearFilters() { q.value = ''; status.value = ''; style.value = ''; brand.value = '' }

function downloadCsv() {
  const head = ['SKU', 'Nama', 'Brand', 'Gaya', 'Warna', 'Harga', 'Stok', 'Status']
  const esc = (v: string | number) => `"${String(v).replace(/"/g, '""')}"`
  const body = list.value.map((f) => [f.sku, f.name, f.brand, f.style, f.colorName, f.price, f.stock, f.status].map(esc).join(','))
  const url = URL.createObjectURL(new Blob([[head.join(','), ...body].join('\n')], { type: 'text/csv;charset=utf-8' }))
  const a = document.createElement('a'); a.href = url; a.download = 'katalog-frame.csv'; a.click(); URL.revokeObjectURL(url)
}
const stockText = (f: Frame) => (f.stock === 0 ? 'RESTOCK LAB (0 PCS)' : f.stock <= 1 ? `LIMITED BATCH: ${f.stock} PCS` : `READY STOCK: ${f.stock} PCS`)
</script>

<template>
  <div>
    <div class="flex flex-wrap items-center justify-between gap-2 text-[11px] font-semibold uppercase tracking-wider"><p><span class="text-brown">Katalog produk</span> <span class="mx-1 text-muted">/</span> Manajemen inventaris frame</p><span class="inline-flex items-center gap-2 rounded-full bg-sand px-3 py-1.5 normal-case tracking-normal"><span class="h-2 w-2 rounded-full border-2 border-ink" />Operator aktif — Balikpapan</span></div>
    <div class="mt-3 flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
      <h1 class="text-4xl sm:text-5xl">Kelola Produk Frame Kacamata</h1>
      <div class="flex flex-wrap gap-2"><BaseButton variant="secondary" size="lg" caps @click="downloadCsv"><AppIcon name="download" :size="15" />Unduh CSV</BaseButton><BaseButton size="lg" @click="openAdd"><AppIcon name="plus" :size="16" />Tambah Frame Baru</BaseButton></div>
    </div>

    <dl class="mt-6 grid grid-cols-2 gap-4 xl:grid-cols-4">
      <div v-for="s in stats" :key="s.l" class="panel relative overflow-hidden p-5 pb-6">
        <div class="flex items-center justify-between"><dt class="caps">{{ s.l }}</dt><span class="grid h-9 w-9 place-items-center rounded-lg bg-sand"><AppIcon :name="s.i" :size="16" /></span></div>
        <dd class="mt-2 flex items-end justify-between gap-2"><span class="font-display text-5xl leading-none">{{ s.v }}</span><span class="rounded bg-peach/50 px-2 py-1 font-mono text-[10px] font-semibold">{{ s.tag }}</span></dd>
        <p class="mt-3 text-xs text-muted">{{ s.note }}</p>
        <span class="absolute inset-x-0 bottom-0 h-1" :class="s.bar" />
      </div>
    </dl>

    <section class="panel mt-6 p-5" aria-label="Filter produk">
      <div class="grid gap-3 md:grid-cols-2 xl:grid-cols-[1.4fr_1fr_1fr_1fr_auto]">
        <div class="relative flex flex-1 items-center"><AppIcon name="search" :size="16" class="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2" /><input v-model="q" type="search" aria-label="Cari frame" placeholder="Cari frame berdasarkan nama, SKU…" class="w-full rounded-lg bg-sand py-3 pl-11 pr-3 text-sm" /></div>
        <div class="rounded-lg bg-sand px-4 py-2"><span class="caps !text-[10px] block">Status</span><BaseSelect v-model="status" :options="statusOptions" label="Filter status" appearance="inline" /></div>
        <div class="rounded-lg bg-sand px-4 py-2"><span class="caps !text-[10px] block">Gaya</span><BaseSelect v-model="style" :options="styleOptions" label="Filter gaya" appearance="inline" /></div>
        <div class="rounded-lg bg-sand px-4 py-2"><span class="caps !text-[10px] block">Brand</span><BaseSelect v-model="brand" :options="brandOptions" label="Filter brand" appearance="inline" /></div>
        <button class="grid h-11 w-11 place-items-center rounded-lg hover:bg-sand" aria-label="Reset filter" @click="clearFilters"><AppIcon name="refresh" :size="18" /></button>
      </div>
      <p class="mt-4 flex flex-wrap items-center gap-2 text-[10px] font-semibold uppercase tracking-wider"><span>Filter aktif:</span><span class="rounded-full bg-sand px-3 py-1.5 font-mono">Menampilkan {{ list.length }} produk</span></p>
    </section>

    <div v-if="!list.length" class="mt-6"><EmptyState title="Tidak ada produk" hint="Ubah filter atau tambahkan produk baru."><BaseButton variant="secondary" @click="clearFilters">Reset filter</BaseButton></EmptyState></div>
    <section v-else class="panel mt-6 overflow-hidden">
      <div class="hidden overflow-x-auto md:block">
        <table class="w-full text-left text-sm">
          <thead class="bg-sand/70 text-[10px] uppercase tracking-wider text-muted"><tr><th class="px-5 py-4 font-medium">Visual</th><th class="px-3 py-4 font-medium">Nama frame & desainer</th><th class="px-3 py-4 font-medium">Karakter & keselarasan wajah</th><th class="px-3 py-4 text-right font-medium">Harga resmi</th><th class="px-3 py-4 text-center font-medium">Status display toko</th><th class="px-5 py-4 text-right font-medium">Aksi operator</th></tr></thead>
          <tbody>
            <tr v-for="f in rows" :key="f.id" class="border-t border-line align-middle" :class="{ 'opacity-70': f.status !== 'active' }">
              <td class="px-5 py-4"><div class="h-14 w-20 overflow-hidden rounded"><SmartImage :src="mainImage(f, true)" :alt="f.name" :shape="f.shape" :color="colorHex(f.color)" /></div></td>
              <td class="px-3 py-4"><p class="flex items-center gap-2 font-display text-xl leading-tight">{{ f.name }}<span v-if="f.status === 'inactive'" class="rounded bg-sand px-2 py-0.5 font-sans text-[10px]">Draft</span></p><p class="mt-1 text-[10px] font-semibold uppercase tracking-wider text-brown">{{ f.brand }} • {{ f.origin }}</p><p class="mt-1 flex items-center gap-1.5 text-xs"><span class="h-2.5 w-2.5 rounded-full" :style="{ background: colorHex(f.color) }" />{{ f.colorName }}</p></td>
              <td class="px-3 py-4"><span class="tag">{{ f.shapeLabel }} · {{ STYLES.find((s) => s.value === f.style)?.label }}</span><p class="mt-1.5 flex items-center gap-1.5 text-xs"><AppIcon name="check-circle" :size="13" />Optimal: {{ joinLabels(FACE_SHAPES, f.faceShapes) }}</p><p class="mt-1 font-mono text-[10px] text-muted">{{ f.lensMm }} □ {{ f.bridgeMm }} - {{ f.templeMm }} mm</p></td>
              <td class="px-3 py-4 text-right"><p class="font-display text-2xl leading-none"><span class="mr-1 text-sm">Rp</span>{{ new Intl.NumberFormat('id-ID').format(f.price) }}</p><p class="mt-1 font-mono text-[10px] font-semibold uppercase" :class="f.stock === 0 ? 'text-danger' : 'text-muted'">{{ stockText(f) }}</p></td>
              <td class="px-3 py-4 text-center"><button role="switch" :aria-checked="f.status === 'active'" :aria-label="`Status ${f.name}`" class="relative h-7 w-12 rounded-full transition-colors" :class="f.status === 'active' ? 'bg-ink' : 'bg-stone'" @click="toggle(f)"><span class="absolute top-1 h-5 w-5 rounded-full bg-white transition-all" :class="f.status === 'active' ? 'left-6' : 'left-1'" /></button><p class="mt-1 text-[10px] font-semibold uppercase tracking-wider">{{ f.status === 'active' ? 'Aktif' : 'Nonaktif' }}</p></td>
              <td class="px-5 py-4"><div class="flex justify-end gap-1"><RouterLink v-if="f.status === 'active'" :to="`/frames/${f.id}`" class="grid h-9 w-9 place-items-center rounded hover:bg-sand" aria-label="Lihat di toko"><AppIcon name="external" :size="16" /></RouterLink><button class="grid h-9 w-9 place-items-center rounded hover:bg-sand" aria-label="Ubah" @click="openEdit(f)"><AppIcon name="pencil" :size="16" /></button><button class="grid h-9 w-9 place-items-center rounded hover:bg-sand" aria-label="Hapus" @click="deleting = f"><AppIcon name="trash" :size="16" /></button></div></td>
            </tr>
          </tbody>
        </table>
      </div>
      <ul class="divide-y divide-line md:hidden">
        <li v-for="f in rows" :key="f.id" class="p-4" :class="{ 'opacity-70': f.status !== 'active' }">
          <div class="flex gap-3"><div class="h-16 w-20 shrink-0 overflow-hidden rounded"><SmartImage :src="mainImage(f, true)" :alt="f.name" :shape="f.shape" :color="colorHex(f.color)" /></div>
            <div class="min-w-0 flex-1"><p class="font-display text-xl leading-tight">{{ f.name }}</p><p class="text-[10px] font-semibold uppercase tracking-wider text-brown">{{ f.brand }}</p><p class="mt-1 text-sm">{{ rupiah(f.price) }}</p></div>
            <button role="switch" :aria-checked="f.status === 'active'" :aria-label="`Status ${f.name}`" class="relative h-7 w-12 shrink-0 self-start rounded-full" :class="f.status === 'active' ? 'bg-ink' : 'bg-stone'" @click="toggle(f)"><span class="absolute top-1 h-5 w-5 rounded-full bg-white transition-all" :class="f.status === 'active' ? 'left-6' : 'left-1'" /></button></div>
          <p class="mt-2 font-mono text-[10px] font-semibold uppercase" :class="f.stock === 0 ? 'text-danger' : 'text-muted'">{{ stockText(f) }}</p>
          <div class="mt-3 flex gap-2"><BaseButton variant="secondary" size="sm" @click="openEdit(f)">Ubah</BaseButton><BaseButton variant="ghost" size="sm" class="!text-danger" @click="deleting = f">Hapus</BaseButton></div>
        </li>
      </ul>
      <div class="flex flex-col gap-3 border-t border-line px-5 py-4 text-sm sm:flex-row sm:items-center sm:justify-between">
        <p>Menampilkan <b>{{ rows.length }}</b> dari <b>{{ list.length }}</b> frame terkurasi</p>
        <div v-if="pages > 1" class="flex items-center gap-1 text-xs"><button class="rounded px-3 py-2 font-semibold uppercase tracking-wider disabled:text-muted/50" :disabled="page === 1" @click="page--">Sebelumnya</button><button v-for="n in pages" :key="n" class="h-8 w-8 rounded font-semibold" :class="n === page ? 'bg-ink text-white' : 'hover:bg-sand'" :aria-current="n === page" @click="page = n">{{ n }}</button><button class="rounded px-3 py-2 font-semibold uppercase tracking-wider disabled:text-muted/50" :disabled="page === pages" @click="page++">Selanjutnya</button></div>
      </div>
    </section>

    <div class="mt-8 grid gap-5 lg:grid-cols-3">
      <section class="panel p-6"><div class="flex justify-between"><p class="eyebrow">Rekomendasi morfologi</p><AppIcon name="face" :size="20" /></div><h2 class="mt-2 text-3xl">Kesesuaian Bentuk Wajah</h2><p class="mt-2 text-sm text-muted">Sebaran katalog saat ini berdasarkan bentuk wajah yang cocok.</p>
        <ul class="mt-5 space-y-3"><li v-for="d in faceDist" :key="d.label"><div class="flex justify-between text-sm"><span>{{ d.label }}</span><span class="font-mono text-xs font-semibold">{{ d.pct }}% ({{ d.n }} Frame)</span></div><div class="mt-1 h-1.5 rounded-full bg-sand"><div class="h-full rounded-full bg-brown" :style="{ width: d.pct + '%' }" /></div></li></ul></section>
      <section class="panel p-6"><div class="flex justify-between"><p class="eyebrow !text-ink">Sinkronisasi toko</p><AppIcon name="laptop" :size="20" /></div><h2 class="mt-2 text-3xl">Koneksi Saluran Checkout</h2><p class="mt-2 text-sm text-muted">Pembaruan status di sini otomatis mengatur tombol checkout di etalase pembeli.</p>
        <div class="mt-5 space-y-2 rounded-lg bg-sand p-3 text-xs"><p class="flex items-center justify-between"><span class="caps !text-[10px]">Status API storefront</span><span class="rounded bg-sage px-2 py-1 font-mono font-semibold text-sageink">{{ USE_API ? 'Terhubung' : 'Mode statis' }}</span></p><p class="flex items-center justify-between"><span class="caps !text-[10px]">Sumber data</span><span class="font-mono font-semibold">{{ USE_API ? 'Backend FastAPI' : 'Data statis lokal' }}</span></p></div>
        <BaseButton v-if="canReset" variant="secondary" block class="mt-4" @click="reset(); notify('Data dikembalikan ke contoh awal')"><AppIcon name="refresh" :size="15" />Reset data contoh</BaseButton></section>
      <section class="panel p-6"><div class="flex justify-between"><p class="eyebrow !text-ink">Panduan visual</p><AppIcon name="camera" :size="20" /></div><h2 class="mt-2 text-3xl">Standar Fotografi Katalog</h2><p class="mt-2 text-sm text-muted">Pastikan spesifikasi foto berikut dipenuhi saat mengunggah:</p>
        <ul class="mt-4 space-y-3 text-sm"><li v-for="t in ['Latar belakang netral hangat (Warm Ivory #FAF8F5).', 'Rasio sudut 3/4 frontal dengan shadow halus 5%.', 'Resolusi minimal 1600 × 1200 px tanpa watermark.']" :key="t" class="flex gap-2"><AppIcon name="check" :size="16" class="mt-0.5" />{{ t }}</li></ul></section>
    </div>

    <ProductFormModal v-if="formOpen" :frame="editing" @save="save" @close="formOpen = false" />
    <div v-if="deleting" class="fixed inset-0 z-50 grid place-items-center bg-ink/50 p-4" role="alertdialog" aria-modal="true"><div class="w-full max-w-sm rounded-2xl bg-white p-6"><h2 class="text-2xl">Hapus produk?</h2><p class="mt-2 text-sm text-muted">“{{ deleting.name }}” akan dihapus permanen dan tidak bisa dikembalikan.</p><div class="mt-6 flex justify-end gap-2"><BaseButton variant="ghost" @click="deleting = null">Batal</BaseButton><BaseButton variant="danger" @click="confirmDelete">Hapus</BaseButton></div></div></div>
    <p v-if="toast" class="fixed bottom-4 left-1/2 z-50 -translate-x-1/2 rounded-full bg-ink px-5 py-2.5 text-sm text-white" role="status">{{ toast }}</p>
  </div>
</template>
