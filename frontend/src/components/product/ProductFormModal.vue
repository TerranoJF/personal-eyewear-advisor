<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import ProductImageSlots from '@/components/admin/ProductImageSlots.vue'
import { USE_API } from '@/services/api'
import { COLORS, FACE_SHAPES, FRAME_SHAPES, STYLES, USAGES, labelOf } from '@/data/categories'
import type { ColorKey, Frame, FrameStatus, Variant } from '@/types'
import BaseSelect from '@/components/ui/BaseSelect.vue'

type Draft = Omit<Frame, 'id'>
const props = defineProps<{ frame: Frame | null }>() // null = tambah baru
const emit = defineEmits<{ save: [data: Draft]; close: [] }>()

const blank = (): Draft => ({
  sku: '', name: '', brand: '', origin: '', material: '', subtitle: '', description: '', price: 0, shape: 'round', shapeLabel: 'Bulat',
  style: 'minimalis', usage: [], color: 'hitam', colorName: 'Hitam', faceShapes: [], lensMm: 48, bridgeMm: 20, templeMm: 145, weightG: 10,
  stock: 1, bridgeType: 'Standar', lensType: 'Lensa Standar Anti-Gores', status: 'inactive', popularity: 50, purchaseUrl: '', variants: [],
})
const form = reactive<Draft>(blank())
const errors = ref<Record<string, string>>({})
const variantColorOptions: { value: ColorKey | ''; label: string }[] = [
  { value: '', label: 'Tidak dipetakan' },
  ...COLORS,
]
const statusOptions: { value: FrameStatus; label: string }[] = [
  { value: 'active', label: 'Aktif' },
  { value: 'inactive', label: 'Nonaktif' },
  { value: 'pending', label: 'Menunggu validasi' },
  { value: 'revision', label: 'Perlu revisi' },
]
watch(() => props.frame, (f) => {
  Object.assign(form, f ? { ...f, usage: [...f.usage], faceShapes: [...f.faceShapes], variants: f.variants?.map((v) => ({ ...v })) ?? [] } : blank())
  errors.value = {}
}, { immediate: true })
watch(() => form.shape, (s) => { form.shapeLabel = labelOf(FRAME_SHAPES, s) })

const title = computed(() => (props.frame ? 'Ubah produk frame' : 'Tambah frame baru'))
function toggle<T>(list: T[], v: T) { const i = list.indexOf(v); i >= 0 ? list.splice(i, 1) : list.push(v) }
function addVariant() {
  const variants = form.variants ?? (form.variants = [])
  variants.push({ name: '', hex: '#808080' })
}
function removeVariant(index: number) { form.variants?.splice(index, 1) }
function isColorKey(value: string): value is ColorKey { return COLORS.some((color) => color.value === value) }
function setVariantColor(variant: Variant, value: string) {
  if (isColorKey(value)) variant.color = value
  else delete variant.color
}

function submit() {
  const e: Record<string, string> = {}
  if (!form.name.trim()) e.name = 'Nama wajib diisi.'
  if (!form.brand.trim()) e.brand = 'Brand wajib diisi.'
  if (!form.sku.trim()) e.sku = 'SKU wajib diisi.'
  if (!(form.price > 0)) e.price = 'Harga harus lebih dari 0.'
  if (!form.usage.length) e.usage = 'Pilih minimal satu penggunaan.'
  if (!form.faceShapes.length) e.faceShapes = 'Pilih minimal satu bentuk wajah.'
  if (form.purchaseUrl && !/^https?:\/\//.test(form.purchaseUrl)) e.purchaseUrl = 'Tautan harus diawali http:// atau https://'
  if (form.variants?.some((variant) => !variant.name.trim() || !/^#[0-9A-Fa-f]{6}$/.test(variant.hex))) {
    e.variants = 'Lengkapi nama dan warna semua varian, atau hapus baris yang kosong.'
  } else if (form.variants?.some((variant) => variant.imageUrl && !/^(https?:\/\/|\/)/.test(variant.imageUrl))) {
    e.variants = 'URL foto varian harus berupa tautan http(s) atau path lokal yang diawali /.'
  }
  errors.value = e
  if (Object.keys(e).length) return
  emit('save', {
    ...form,
    name: form.name.trim(),
    brand: form.brand.trim(),
    sku: form.sku.trim().toUpperCase(),
    purchaseUrl: form.purchaseUrl?.trim() || undefined,
    variants: form.variants?.map((variant) => ({ ...variant, name: variant.name.trim(), imageUrl: variant.imageUrl?.trim() || undefined })),
  })
}
</script>

<template>
  <div class="fixed inset-0 z-50 flex items-end justify-center bg-ink/50 sm:items-center sm:p-4" role="dialog" aria-modal="true" :aria-label="title" @keydown.esc="emit('close')">
    <form class="flex max-h-[92vh] w-full max-w-3xl flex-col rounded-t-2xl bg-white sm:rounded-2xl" novalidate @submit.prevent="submit">
      <header class="flex items-center justify-between border-b border-line px-5 py-4"><h2 class="text-2xl">{{ title }}</h2><button type="button" class="grid h-9 w-9 place-items-center rounded-full hover:bg-sand" aria-label="Tutup" @click="emit('close')">✕</button></header>
      <div class="grid gap-4 overflow-y-auto px-5 py-5 sm:grid-cols-2">
        <div><label class="label" for="p-name">Nama</label><input id="p-name" v-model="form.name" class="field" /><p v-if="errors.name" class="mt-1 text-xs text-danger">{{ errors.name }}</p></div>
        <div><label class="label" for="p-sku">SKU</label><input id="p-sku" v-model="form.sku" class="field font-mono" /><p v-if="errors.sku" class="mt-1 text-xs text-danger">{{ errors.sku }}</p></div>
        <div><label class="label" for="p-brand">Brand</label><input id="p-brand" v-model="form.brand" class="field" /><p v-if="errors.brand" class="mt-1 text-xs text-danger">{{ errors.brand }}</p></div>
        <div><label class="label" for="p-origin">Asal</label><input id="p-origin" v-model="form.origin" class="field" /></div>
        <div><label class="label" for="p-mat">Material</label><input id="p-mat" v-model="form.material" class="field" /></div>
        <div><label class="label" for="p-sub">Subjudul katalog</label><input id="p-sub" v-model="form.subtitle" class="field" /></div>
        <div><label class="label" for="p-price">Harga (Rp)</label><input id="p-price" v-model.number="form.price" type="number" min="0" step="10000" class="field" /><p v-if="errors.price" class="mt-1 text-xs text-danger">{{ errors.price }}</p></div>
        <div><label class="label" for="p-stock">Stok (unit)</label><input id="p-stock" v-model.number="form.stock" type="number" min="0" class="field" /></div>
        <div><label class="label" for="p-shape">Bentuk frame</label><BaseSelect id="p-shape" v-model="form.shape" :options="FRAME_SHAPES" label="Bentuk frame" appearance="field" /></div>
        <div><label class="label" for="p-style">Gaya</label><BaseSelect id="p-style" v-model="form.style" :options="STYLES" label="Gaya frame" appearance="field" /></div>
        <div><label class="label" for="p-color">Warna dasar</label><BaseSelect id="p-color" v-model="form.color" :options="COLORS" label="Warna dasar" appearance="field" /></div>
        <div><label class="label" for="p-cname">Nama warna</label><input id="p-cname" v-model="form.colorName" class="field" /></div>
        <div class="grid grid-cols-4 gap-2 sm:col-span-2">
          <div><label class="label" for="p-l">Lensa</label><input id="p-l" v-model.number="form.lensMm" type="number" class="field" /></div>
          <div><label class="label" for="p-b">Bridge</label><input id="p-b" v-model.number="form.bridgeMm" type="number" class="field" /></div>
          <div><label class="label" for="p-t">Tangkai</label><input id="p-t" v-model.number="form.templeMm" type="number" class="field" /></div>
          <div><label class="label" for="p-w">Bobot (g)</label><input id="p-w" v-model.number="form.weightG" type="number" step="0.1" class="field" /></div>
        </div>
        <div><label class="label" for="p-bt">Tipe bridge</label><input id="p-bt" v-model="form.bridgeType" class="field" /></div>
        <div><label class="label" for="p-lt">Lensa bawaan</label><input id="p-lt" v-model="form.lensType" class="field" /></div>

        <fieldset class="sm:col-span-2"><legend class="label">Penggunaan</legend>
          <div class="flex flex-wrap gap-2"><label v-for="u in USAGES" :key="u.value" class="chip" :class="{ 'chip-on': form.usage.includes(u.value) }"><input type="checkbox" class="sr-only" :checked="form.usage.includes(u.value)" @change="toggle(form.usage, u.value)" />{{ u.label }}</label></div>
          <p v-if="errors.usage" class="mt-1 text-xs text-danger">{{ errors.usage }}</p></fieldset>
        <fieldset class="sm:col-span-2"><legend class="label">Cocok untuk bentuk wajah</legend>
          <div class="flex flex-wrap gap-2"><label v-for="s in FACE_SHAPES" :key="s.value" class="chip" :class="{ 'chip-on': form.faceShapes.includes(s.value) }"><input type="checkbox" class="sr-only" :checked="form.faceShapes.includes(s.value)" @change="toggle(form.faceShapes, s.value)" />{{ s.label }}</label></div>
          <p v-if="errors.faceShapes" class="mt-1 text-xs text-danger">{{ errors.faceShapes }}</p></fieldset>

        <div class="sm:col-span-2"><label class="label" for="p-url">Tautan pembelian (opsional)</label><input id="p-url" v-model="form.purchaseUrl" type="url" placeholder="https://" class="field" /><p v-if="errors.purchaseUrl" class="mt-1 text-xs text-danger">{{ errors.purchaseUrl }}</p></div>
        <fieldset class="sm:col-span-2">
          <div class="flex items-center justify-between gap-3"><legend class="label !mb-0">Varian warna</legend><BaseButton variant="outline" size="sm" @click="addVariant">Tambah varian</BaseButton></div>
          <p class="mt-1 text-xs text-muted">Pemetaan warna membantu rekomendasi. Bobot dan ukuran frame tetap sama untuk semua varian.</p>
          <div v-if="form.variants?.length" class="mt-3 space-y-3">
            <div v-for="(variant, index) in form.variants" :key="index" class="grid gap-2 rounded-lg bg-sand p-3 sm:grid-cols-[1fr_auto_1fr_1.2fr_auto] sm:items-end">
              <div><label class="label" :for="`variant-name-${index}`">Nama</label><input :id="`variant-name-${index}`" v-model="variant.name" class="field" placeholder="Hitam doff" /></div>
              <div><label class="label" :for="`variant-hex-${index}`">Warna</label><input :id="`variant-hex-${index}`" v-model="variant.hex" type="color" class="h-11 w-full rounded-lg bg-white p-1" /></div>
              <div><label class="label" :for="`variant-color-${index}`">Kategori warna</label><BaseSelect :id="`variant-color-${index}`" :model-value="variant.color ?? ''" :options="variantColorOptions" label="Kategori warna" appearance="field" @update:model-value="setVariantColor(variant, $event)" /></div>
              <div><label class="label" :for="`variant-image-${index}`">Foto khusus (opsional)</label><input :id="`variant-image-${index}`" v-model="variant.imageUrl" class="field" placeholder="/images/frames/..." /></div>
              <BaseButton variant="ghost" size="sm" class="!text-danger" :aria-label="`Hapus varian ${variant.name || index + 1}`" @click="removeVariant(index)">Hapus</BaseButton>
            </div>
          </div>
          <p v-if="errors.variants" class="mt-2 text-xs text-danger">{{ errors.variants }}</p>
        </fieldset>
        <div class="sm:col-span-2"><label class="label" for="p-desc">Deskripsi</label><textarea id="p-desc" v-model="form.description" rows="3" class="field" /></div>
        <div class="sm:col-span-2"><label class="label" for="p-status">Status tampil di toko</label><BaseSelect id="p-status" v-model="form.status" :options="statusOptions" label="Status tampil di toko" appearance="field" class="sm:max-w-xs" /><p v-if="USE_API" class="mt-1 text-[11px] text-muted">Produk hanya bisa diaktifkan setelah foto tampak depan diunggah.</p></div>

        <section class="sm:col-span-2" aria-label="Foto produk">
          <p class="label">Foto produk</p>
          <ProductImageSlots v-if="USE_API && frame" :frame-id="frame.id" />
          <p v-else-if="USE_API" class="rounded-lg bg-sand px-4 py-3 text-sm text-muted">Simpan produk dulu (sebagai draft). Setelah itu bagian unggah foto muncul di sini.</p>
          <p v-else class="rounded-lg bg-sand px-4 py-3 text-sm text-muted">Mode statis: letakkan file foto di <span class="font-mono">public/images/frames/</span> sesuai SKU. Unggah lewat panel hanya tersedia dengan backend.</p>
        </section>
      </div>
      <footer class="flex justify-end gap-2 border-t border-line px-5 py-4"><BaseButton variant="ghost" @click="emit('close')">Batal</BaseButton><BaseButton type="submit">Simpan</BaseButton></footer>
    </form>
  </div>
</template>
