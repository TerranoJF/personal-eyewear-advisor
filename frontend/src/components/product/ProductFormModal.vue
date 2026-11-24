<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import ProductImageSlots from '@/components/admin/ProductImageSlots.vue'
import { USE_API } from '@/services/api'
import { COLORS, FACE_SHAPES, FRAME_SHAPES, STYLES, USAGES, labelOf } from '@/data/categories'
import type { Frame } from '@/types'

type Draft = Omit<Frame, 'id'>
const props = defineProps<{ frame: Frame | null }>() // null = tambah baru
const emit = defineEmits<{ save: [data: Draft]; close: [] }>()

const blank = (): Draft => ({
  sku: '', name: '', brand: '', origin: '', material: '', subtitle: '', description: '', price: 0, shape: 'round', shapeLabel: 'Bulat',
  style: 'minimalis', usage: [], color: 'hitam', colorName: 'Hitam', faceShapes: [], lensMm: 48, bridgeMm: 20, templeMm: 145, weightG: 10,
  stock: 1, bridgeType: 'Standar', lensType: 'Lensa Standar Anti-Gores', status: 'inactive', popularity: 50, purchaseUrl: '',
})
const form = reactive<Draft>(blank())
const errors = ref<Record<string, string>>({})
watch(() => props.frame, (f) => {
  Object.assign(form, f ? { ...f, usage: [...f.usage], faceShapes: [...f.faceShapes] } : blank())
  errors.value = {}
}, { immediate: true })
watch(() => form.shape, (s) => { form.shapeLabel = labelOf(FRAME_SHAPES, s) })

const title = computed(() => (props.frame ? 'Ubah produk frame' : 'Tambah frame baru'))
function toggle<T>(list: T[], v: T) { const i = list.indexOf(v); i >= 0 ? list.splice(i, 1) : list.push(v) }

function submit() {
  const e: Record<string, string> = {}
  if (!form.name.trim()) e.name = 'Nama wajib diisi.'
  if (!form.brand.trim()) e.brand = 'Brand wajib diisi.'
  if (!form.sku.trim()) e.sku = 'SKU wajib diisi.'
  if (!(form.price > 0)) e.price = 'Harga harus lebih dari 0.'
  if (!form.usage.length) e.usage = 'Pilih minimal satu penggunaan.'
  if (!form.faceShapes.length) e.faceShapes = 'Pilih minimal satu bentuk wajah.'
  if (form.purchaseUrl && !/^https?:\/\//.test(form.purchaseUrl)) e.purchaseUrl = 'Tautan harus diawali http:// atau https://'
  errors.value = e
  if (Object.keys(e).length) return
  emit('save', { ...form, name: form.name.trim(), brand: form.brand.trim(), sku: form.sku.trim().toUpperCase(), purchaseUrl: form.purchaseUrl?.trim() || undefined })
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
        <div><label class="label" for="p-shape">Bentuk frame</label><select id="p-shape" v-model="form.shape" class="field"><option v-for="s in FRAME_SHAPES" :key="s.value" :value="s.value">{{ s.label }}</option></select></div>
        <div><label class="label" for="p-style">Gaya</label><select id="p-style" v-model="form.style" class="field"><option v-for="s in STYLES" :key="s.value" :value="s.value">{{ s.label }}</option></select></div>
        <div><label class="label" for="p-color">Warna dasar</label><select id="p-color" v-model="form.color" class="field"><option v-for="c in COLORS" :key="c.value" :value="c.value">{{ c.label }}</option></select></div>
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
        <div class="sm:col-span-2"><label class="label" for="p-desc">Deskripsi</label><textarea id="p-desc" v-model="form.description" rows="3" class="field" /></div>
        <div class="sm:col-span-2"><label class="label" for="p-status">Status tampil di toko</label><select id="p-status" v-model="form.status" class="field sm:max-w-xs"><option value="active">Aktif</option><option value="inactive">Nonaktif</option></select><p v-if="USE_API" class="mt-1 text-[11px] text-muted">Produk hanya bisa diaktifkan setelah foto tampak depan diunggah.</p></div>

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
