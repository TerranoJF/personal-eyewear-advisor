<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import AppIcon from '@/components/ui/AppIcon.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseSelect from '@/components/ui/BaseSelect.vue'
import EmptyState from '@/components/ui/EmptyState.vue'
import ErrorState from '@/components/ui/ErrorState.vue'
import LoadingState from '@/components/ui/LoadingState.vue'
import FrameCard from '@/components/product/FrameCard.vue'
import { COLORS, FACE_SHAPES, STYLES } from '@/data/categories'
import { useFrames } from '@/stores/framesStore'

const { publicFrames, loading, error, loadPublic } = useFrames()
onMounted(loadPublic)

const q = ref('')
const sort = ref('populer')
const sortOptions = [
  { value: 'populer', label: 'Paling Populer' },
  { value: 'murah', label: 'Harga Terendah' },
  { value: 'mahal', label: 'Harga Tertinggi' },
  { value: 'nama', label: 'Nama A–Z' },
]
const face = ref('')
const style = ref('')
const color = ref('')

const list = computed(() => {
  const s = q.value.trim().toLowerCase()
  const out = publicFrames.value.filter((f) =>
    (!s || `${f.name} ${f.brand} ${f.material} ${f.subtitle}`.toLowerCase().includes(s)) &&
    (!face.value || f.faceShapes.includes(face.value as never)) &&
    (!style.value || f.style === style.value) && (!color.value || f.color === color.value))
  const by: Record<string, (a: typeof out[number], b: typeof out[number]) => number> = {
    populer: (a, b) => b.popularity - a.popularity,
    murah: (a, b) => a.price - b.price,
    mahal: (a, b) => b.price - a.price,
    nama: (a, b) => a.name.localeCompare(b.name),
  }
  return [...out].sort(by[sort.value])
})
function reset() { q.value = ''; face.value = ''; style.value = ''; color.value = ''; sort.value = 'populer' }
</script>

<template>
  <div class="container-page py-10">
    <div class="flex flex-col gap-6 md:flex-row md:items-end md:justify-between">
      <div>
        <p class="eyebrow inline-flex items-center gap-2"><AppIcon name="eye" :size="14" />Koleksi eksklusif Indonesia</p>
        <h1 class="mt-3 text-4xl sm:text-5xl">Katalog Frame Kacamata</h1>
        <p class="mt-3 max-w-xl text-muted">Pilihan frame terkurasi untuk kenyamanan dan gaya harian Anda. Belanja langsung secara online.</p>
      </div>
      <RouterLink to="/advisor" class="flex items-center gap-4 rounded-xl bg-sand px-5 py-4 hover:bg-stone/70">
        <span class="grid h-12 w-12 place-items-center rounded-lg bg-peach"><AppIcon name="face" :size="22" /></span>
        <span><span class="eyebrow block !text-[10px] !text-muted">Panduan proporsi</span><span class="mt-0.5 flex items-center gap-1.5 font-medium">Cari Sesuai Bentuk Wajah <AppIcon name="arrow-right" :size="15" /></span></span>
      </RouterLink>
    </div>

    <section class="panel mt-8 p-5 sm:p-8" aria-label="Filter katalog">
      <div class="flex flex-col gap-3 md:flex-row md:items-center">
        <div class="relative flex-1">
          <AppIcon name="search" :size="16" class="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-ink/70" />
          <input v-model="q" type="search" aria-label="Cari frame" placeholder="Cari nama frame, material, atau brand…" class="w-full rounded-lg bg-sand py-3.5 pl-11 pr-4 text-sm placeholder:text-muted/70" />
        </div>
        <div class="flex flex-col gap-2 sm:flex-row sm:items-center sm:gap-3">
          <span class="caps">Urutkan</span>
          <BaseSelect v-model="sort" :options="sortOptions" label="Urutkan" appearance="filter" :full-width="false" />
        </div>
      </div>
      <hr class="my-6 border-line" />
      <div class="space-y-4">
        <div class="flex flex-col gap-2 sm:flex-row sm:items-center sm:gap-6"><span class="caps sm:w-28">Bentuk wajah</span>
          <div class="flex flex-wrap gap-2"><button class="chip" :class="{ 'chip-on': !face }" @click="face = ''">Semua</button><button v-for="s in FACE_SHAPES" :key="s.value" class="chip" :class="{ 'chip-on': face === s.value }" @click="face = s.value">{{ s.label }}</button></div></div>
        <div class="flex flex-col gap-2 sm:flex-row sm:items-center sm:gap-6"><span class="caps sm:w-28">Karakter gaya</span>
          <div class="flex flex-wrap gap-2"><button class="chip" :class="{ 'chip-on': !style }" @click="style = ''">Semua</button><button v-for="s in STYLES.filter((x) => x.value !== 'elegan')" :key="s.value" class="chip" :class="{ 'chip-on': style === s.value }" @click="style = s.value">{{ s.value === 'bold' ? 'Bold' : s.label }}</button></div></div>
        <div class="flex flex-col gap-2 sm:flex-row sm:items-center sm:gap-6"><span class="caps sm:w-28">Warna frame</span>
          <div class="flex flex-wrap gap-2"><button class="chip" :class="{ 'chip-on': !color }" @click="color = ''">Semua</button><button v-for="c in COLORS" :key="c.value" class="chip" :class="{ 'chip-on': color === c.value }" @click="color = c.value"><span class="h-2.5 w-2.5 rounded-full border border-black/10" :style="{ background: c.hex }" />{{ c.label }}</button></div></div>
      </div>
      <div class="mt-6 flex items-center justify-between text-sm text-muted">
        <p aria-live="polite">Menampilkan {{ list.length }} frame kacamata terkurasi</p>
        <button class="inline-flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-brown hover:underline" @click="reset"><AppIcon name="refresh" :size="13" />Reset filter</button>
      </div>
    </section>

    <ErrorState v-if="error" class="mt-8" :message="error" @retry="loadPublic" />
    <LoadingState v-else-if="loading && !publicFrames.length" label="Memuat katalog…" />
    <div v-else-if="list.length" class="mt-8 grid grid-cols-1 gap-5 min-[560px]:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
      <FrameCard v-for="f in list" :key="f.id" :frame="f" />
    </div>
    <div v-else class="mt-8"><EmptyState title="Produk tidak ditemukan" hint="Coba ubah atau hapus sebagian filter."><BaseButton variant="secondary" @click="reset">Atur ulang filter</BaseButton></EmptyState></div>

    <section class="relative mt-16 overflow-hidden rounded-2xl bg-peach px-6 py-10 sm:px-12">
      <div class="relative z-10 flex flex-col gap-6 md:flex-row md:items-center md:justify-between">
        <div class="max-w-xl"><p class="eyebrow !text-ink/70">Konsultasi digital mandiri</p>
          <h2 class="mt-2 text-3xl">Belum yakin bentuk yang pas dengan wajah Anda?</h2>
          <p class="mt-2 text-sm leading-relaxed text-ink/70">Dapatkan perkiraan bentuk wajah dan rekomendasi frame tanpa perlu memasang aplikasi.</p></div>
        <BaseButton to="/advisor" size="lg" caps>Coba cari frame sesuai wajah <AppIcon name="sparkle" :size="15" /></BaseButton>
      </div>
      <span class="pointer-events-none absolute -right-16 -top-20 h-72 w-72 rounded-full border border-ink/10" /><span class="pointer-events-none absolute -right-4 -top-8 h-72 w-72 rounded-full border border-ink/10" />
    </section>
  </div>
</template>