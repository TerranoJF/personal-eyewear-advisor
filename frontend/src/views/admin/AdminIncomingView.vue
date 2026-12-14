<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue'
import AppIcon from '@/components/ui/AppIcon.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import EmptyState from '@/components/ui/EmptyState.vue'
import SmartImage from '@/components/ui/SmartImage.vue'
import ProductFormModal from '@/components/product/ProductFormModal.vue'
import { colorHex } from '@/data/categories'
import { mainImage, rupiah } from '@/data/format'
import { USE_API } from '@/services/api'
import { useFrames } from '@/stores/framesStore'
import type { Frame } from '@/types'

type Tab = 'pending' | 'revision' | 'published'
const { frames, byStatus, setStatus, update } = useFrames()
const PER = 10
const page = ref(1)
const tab = ref<Tab>('pending')
const tabs: { k: Tab; l: string }[] = [{ k: 'pending', l: 'Menunggu Validasi' }, { k: 'revision', l: 'Perlu Revisi / Tidak Lengkap' }, { k: 'published', l: 'Telah Divalidasi & Terbit' }]
const selectedId = ref<number | null>(null)
const note = ref('')
const toast = ref('')
const editing = ref<Frame | null>(null)
const formOpen = ref(false)
let timer: ReturnType<typeof setTimeout>

const counts = computed(() => ({ pending: byStatus('pending').length, revision: byStatus('revision').length, published: byStatus('active').length + byStatus('inactive').length }))
const list = computed<Frame[]>(() => tab.value === 'published' ? frames.value.filter((f) => f.status === 'active' || f.status === 'inactive') : byStatus(tab.value))
const pages = computed(() => Math.max(1, Math.ceil(list.value.length / PER)))
const rows = computed(() => list.value.slice((page.value - 1) * PER, page.value * PER))
const selected = computed(() => rows.value.find((f) => f.id === selectedId.value) ?? rows.value[0])
watch(tab, () => { selectedId.value = null; page.value = 1 })
watch(pages, (count) => { if (page.value > count) page.value = count })
watch(selected, (f) => (note.value = f?.revisionNote ?? ''), { immediate: true })

// Checklist: nilai awal diturunkan dari data, operator bisa mengoreksi manual setelah verifikasi.
const checks = reactive<Record<number, boolean[]>>({})
const items = [
  { t: 'Nama Brand & Seri Terisi', s: (f: Frame) => `Terverifikasi: ${f.brand}` },
  { t: 'Format Harga Valid dalam Rupiah (Rp)', s: (f: Frame) => `Harga netto: ${rupiah(f.price)}` },
  { t: 'Pemetaan Bentuk Wajah Terkonfigurasi', s: (f: Frame) => `Rekomendasi algoritma: ${f.faceShapes.join(', ')}` },
  { t: 'Bobot & Ukuran Frame Terverifikasi', s: (f: Frame) => `Berat aktual: ${f.weightG} gram` },
  { t: 'Tautan URL Pembelian Eksternal Aktif', s: () => 'Perlu verifikasi link checkout mitra' },
]
const state = computed(() => {
  const f = selected.value
  if (!f) return []
  return (checks[f.id] ??= [!!f.brand && !!f.name, f.price > 0, f.faceShapes.length > 0, f.weightG > 0 && f.lensMm > 0, !!f.purchaseUrl])
})
const done = computed(() => state.value.filter(Boolean).length)
const hasFrontImage = computed(() => !USE_API || Boolean(selected.value?.images?.some((image) => image.slot === 'front')))
const canPublish = computed(() => !!selected.value && done.value === items.length && hasFrontImage.value && selected.value.status !== 'active')

function notify(m: string) { toast.value = m; clearTimeout(timer); timer = setTimeout(() => (toast.value = ''), 2500) }
function openEditor() {
  if (!selected.value) return
  editing.value = selected.value
  formOpen.value = true
}
function closeEditor() { formOpen.value = false; editing.value = null }
async function saveProduct(data: Omit<Frame, 'id'>) {
  if (!editing.value) return
  try {
    await update(editing.value.id, data)
    notify('Produk diperbarui')
    closeEditor()
  } catch (e) {
    notify((e as Error).message)
  }
}
async function publish() {
  const f = selected.value
  if (!f || !canPublish.value) return
  try { await setStatus(f.id, 'active', ''); notify(`${f.name} diterbitkan ke katalog`) } catch (e) { notify((e as Error).message) }
}
async function revise() {
  const f = selected.value
  if (!f) return
  if (!note.value.trim()) { notify('Tulis catatan revisi untuk mitra terlebih dahulu'); return }
  try { await setStatus(f.id, 'revision', note.value.trim()); notify('Ditandai perlu revisi') } catch (e) { notify((e as Error).message) }
}
const chipFor = (f: Frame) => f.status === 'revision' ? { t: 'Perlu Revisi', c: 'bg-danger/10 text-danger' } : f.status === 'pending' ? { t: 'Menunggu Verifikasi', c: 'bg-peach text-brown-dark' } : { t: f.status === 'active' ? 'Terbit' : 'Nonaktif', c: 'bg-sage text-sageink' }
</script>

<template>
  <div>
    <div class="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
      <div><p class="eyebrow">Quality assurance • kurasi mandiri</p><h1 class="mt-2 text-4xl sm:text-5xl">Validasi Produk Masuk & Update Katalog</h1><p class="mt-3 max-w-2xl text-sm leading-relaxed text-muted">Verifikasi kelengkapan atribut, foto resolusi tinggi, dan kepatuhan harga sebelum produk diaktifkan ke katalog toko online publik.</p></div>
      <div class="shrink-0 rounded-xl bg-sand px-6 py-4 text-center"><p class="caps !text-[10px]">Antrean</p><p class="font-display text-2xl">{{ counts.pending }} Unit</p></div>
    </div>

    <div class="mt-6 flex flex-wrap gap-2" role="tablist">
      <button v-for="t in tabs" :key="t.k" role="tab" :aria-selected="tab === t.k" class="inline-flex items-center gap-2 rounded-lg px-4 py-3 text-sm font-medium" :class="tab === t.k ? 'bg-ink text-white' : 'bg-sand hover:bg-stone'" @click="tab = t.k">{{ t.l }}<span class="grid min-w-5 place-items-center rounded-full px-1.5 py-0.5 text-[10px]" :class="tab === t.k ? 'bg-white/20' : t.k === 'revision' && counts.revision ? 'bg-danger/15 text-danger' : 'bg-stone'">{{ counts[t.k] }}</span></button>
    </div>

    <EmptyState v-if="!list.length" class="mt-6" title="Antrean kosong" hint="Tidak ada produk pada tab ini." />
    <div v-else class="mt-6 grid gap-6 xl:grid-cols-[1.4fr_1fr]">
      <div>
        <ul class="space-y-3">
          <li v-for="f in rows" :key="f.id">
            <button class="panel flex w-full gap-4 p-5 text-left transition-shadow hover:shadow-lg" :class="selected?.id === f.id ? '!shadow-none ring-2 ring-ink' : ''" :aria-pressed="selected?.id === f.id" @click="selectedId = f.id">
              <div class="hidden h-24 w-28 shrink-0 overflow-hidden rounded bg-sand sm:block"><SmartImage :src="mainImage(f, true)" :alt="f.name" :shape="f.shape" :color="colorHex(f.color)" /></div>
              <div class="min-w-0 flex-1">
                <div class="flex flex-wrap items-center gap-2"><span class="rounded px-2 py-1 font-mono text-[10px] font-semibold uppercase" :class="f.kind === 'update' ? 'bg-peach' : 'bg-sage'">{{ f.kind === 'update' ? 'Pembaruan harga & foto' : 'Produk baru masuk' }}</span><span class="font-mono text-[10px] text-muted">ID: {{ f.code ?? f.sku }}</span><span class="ml-auto rounded-full px-3 py-1 text-[10px] font-semibold" :class="chipFor(f).c">{{ chipFor(f).t }}</span></div>
                <p class="mt-2 text-xl font-semibold leading-tight">{{ f.name }}</p>
                <p v-if="f.submittedBy || f.submittedAgo" class="mt-1 text-xs text-muted"><template v-if="f.submittedBy">Pengirim: <b class="text-ink">{{ f.submittedBy }}</b></template><span v-if="f.submittedBy && f.submittedAgo"> · </span><span v-if="f.submittedAgo">{{ f.submittedAgo }}</span></p>
                <div class="mt-3 flex flex-wrap items-end justify-between gap-2"><p class="font-display text-2xl leading-none">{{ rupiah(f.price) }}<span v-if="f.oldPrice" class="ml-2 font-sans text-xs text-muted line-through">{{ rupiah(f.oldPrice) }}</span></p><p class="font-mono text-[10px] uppercase text-muted">{{ f.material }} • {{ f.shapeLabel }} • {{ f.lensMm }}□{{ f.bridgeMm }}-{{ f.templeMm }}</p></div>
              </div>
            </button>
          </li>
        </ul>
        <div class="mt-4 flex flex-col gap-3 text-sm sm:flex-row sm:items-center sm:justify-between">
          <p>Menampilkan <b>{{ rows.length }}</b> dari <b>{{ list.length }}</b> frame</p>
          <div v-if="pages > 1" class="flex items-center gap-1 text-xs">
            <button class="rounded px-3 py-2 font-semibold uppercase tracking-wider disabled:text-muted/50" :disabled="page === 1" @click="page--">Sebelumnya</button>
            <button v-for="n in pages" :key="n" class="h-8 w-8 rounded font-semibold" :class="n === page ? 'bg-ink text-white' : 'hover:bg-sand'" :aria-current="n === page" @click="page = n">{{ n }}</button>
            <button class="rounded px-3 py-2 font-semibold uppercase tracking-wider disabled:text-muted/50" :disabled="page === pages" @click="page++">Selanjutnya</button>
          </div>
        </div>
        <p class="mt-4 flex gap-3 rounded-xl bg-sand p-5 text-sm"><AppIcon name="shield" :size="22" class="shrink-0" /><span><b>Panduan Standar Kurasi eyewear ID</b><br /><span class="text-muted">Pastikan kontras proporsi frame selaras dengan panduan bentuk wajah. Resolusi foto minimal 1600×1200px dengan sudut pandang isometrik dan tampak depan 0° elevasi.</span></span></p>
      </div>

      <aside v-if="selected" class="panel h-fit p-5 sm:p-6 xl:sticky xl:top-6">
        <p class="eyebrow inline-flex items-center gap-2 !text-ink"><span class="h-2 w-2 rounded-full bg-brown" />Pratinjau kurasi langsung</p>
        <div class="mt-2 flex items-start justify-between gap-3"><h2 class="text-3xl leading-tight">{{ selected.name }}</h2><span class="shrink-0 rounded bg-sand px-2 py-1 font-mono text-[10px] font-semibold">SKU: {{ selected.sku }}</span></div>
        <div class="mt-4 aspect-[4/3] overflow-hidden rounded-lg bg-sand"><SmartImage :src="mainImage(selected)" :alt="selected.name" :shape="selected.shape" :color="colorHex(selected.color)" /></div>
        <p class="mt-2 text-xs text-muted">Foto utama: tampak depan ({{ selected.images?.length ?? 0 }}/4 foto terunggah)</p>
        <div v-if="USE_API && !hasFrontImage" class="mt-2 flex flex-wrap items-center justify-between gap-2 rounded-lg bg-danger/5 p-3">
          <p class="text-xs text-danger">Foto tampak depan wajib diunggah sebelum produk dapat diterbitkan.</p>
          <BaseButton size="sm" variant="outline" @click="openEditor"><AppIcon name="camera" :size="13" />Edit & unggah foto</BaseButton>
        </div>
        <BaseButton v-else size="sm" variant="outline" class="mt-3" @click="openEditor"><AppIcon name="pencil" :size="13" />Edit data & varian</BaseButton>
        <dl class="mt-4 grid grid-cols-3 gap-2 rounded-lg bg-sand p-3 text-center"><div><dt class="caps !text-[9px]">Lebar lensa</dt><dd class="font-display text-xl">{{ selected.lensMm }} mm</dd></div><div><dt class="caps !text-[9px]">Jembatan hidung</dt><dd class="font-display text-xl">{{ selected.bridgeMm }} mm</dd></div><div><dt class="caps !text-[9px]">Panjang tangkai</dt><dd class="font-display text-xl">{{ selected.templeMm }} mm</dd></div></dl>

        <div class="mt-6 flex items-center justify-between"><p class="text-xs font-bold uppercase tracking-wider">Checklist atribut wajib</p><p class="font-mono text-[11px] font-semibold text-brown">{{ done }} / {{ items.length }} Lengkap</p></div>
        <ul class="mt-3 space-y-2">
          <li v-for="(it, i) in items" :key="it.t"><label class="flex cursor-pointer items-center gap-3 rounded-lg bg-sand px-4 py-3"><input type="checkbox" class="h-4 w-4 accent-ink" :checked="state[i]" @change="state[i] = !state[i]" /><span class="min-w-0 flex-1"><span class="block text-sm">{{ it.t }}</span><span class="block font-mono text-[10px] font-semibold text-muted">{{ it.s(selected) }}</span></span><AppIcon :name="state[i] ? 'check-circle' : 'x'" :size="18" :class="state[i] ? '' : 'text-muted'" /></label></li>
        </ul>

        <label class="label mt-6 !text-[10px]" for="note">Catatan penolakan / revisi untuk mitra</label>
        <textarea id="note" v-model="note" rows="3" class="w-full rounded-lg bg-sand px-4 py-3 text-sm" placeholder="Tulis alasan jika menolak (misal: foto samping buram, tautan checkout 404)…" />
        <div class="mt-4 grid grid-cols-[1.4fr_1fr] gap-3">
          <BaseButton :disabled="!canPublish" @click="publish"><AppIcon name="check-circle" :size="16" />Setujui & Terbitkan ke Katalog</BaseButton>
          <BaseButton variant="secondary" :disabled="selected.status === 'active'" @click="revise"><AppIcon name="alert" :size="15" />Tandai Revisi</BaseButton>
        </div>
        <p v-if="!canPublish && selected.status !== 'active'" class="mt-2 text-[11px] text-muted">{{ USE_API && !hasFrontImage ? 'Unggah foto tampak depan melalui editor produk, lalu checklist semua atribut.' : 'Semua butir checklist harus lengkap sebelum diterbitkan.' }}</p>
      </aside>
    </div>
    <ProductFormModal v-if="formOpen" :frame="editing" @save="saveProduct" @close="closeEditor" />
    <p v-if="toast" class="fixed bottom-4 left-1/2 z-50 -translate-x-1/2 rounded-full bg-ink px-5 py-2.5 text-sm text-white" role="status">{{ toast }}</p>
  </div>
</template>
