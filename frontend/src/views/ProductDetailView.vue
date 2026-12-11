<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import AppIcon from '@/components/ui/AppIcon.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import EmptyState from '@/components/ui/EmptyState.vue'
import ErrorState from '@/components/ui/ErrorState.vue'
import LoadingState from '@/components/ui/LoadingState.vue'
import SmartImage from '@/components/ui/SmartImage.vue'
import { BUDGETS, FACE_SHAPES, colorHex, joinLabels } from '@/data/categories'
import { frameImages, mainImage, rupiah } from '@/data/format'
import { scoreFrame } from '@/services/recommend'
import { useFrames } from '@/stores/framesStore'
import type { Frame, Variant } from '@/types'

const props = defineProps<{ id: string }>()
const { publicFrames, fetchOne, loadPublic } = useFrames()
const frame = ref<Frame | null>(null)
const busy = ref(true)
const failure = ref('')

const shot = ref(0)
const variant = ref(0)

// Detail dari GET /api/frames/{id}; daftar aktif dimuat untuk bagian "frame serupa".
async function load() {
  busy.value = true
  failure.value = ''
  frame.value = null
  try {
    const [f] = await Promise.all([fetchOne(Number(props.id)), loadPublic()])
    frame.value = f
  } catch (e) {
    failure.value = (e as Error).message
  } finally {
    busy.value = false
  }
}
onMounted(load)
watch(() => props.id, () => { shot.value = 0; variant.value = 0; load() })

const variants = computed<Variant[]>(() => frame.value?.variants?.length ? frame.value.variants : frame.value ? [{ name: frame.value.colorName, hex: colorHex(frame.value.color) }] : [])
const selectedVariant = computed(() => variants.value[variant.value])
// Galeri: hanya slot yang sudah punya foto, urutan tetap (depan, samping, dipakai, detail).
const gallery = computed(() => (frame.value ? frameImages(frame.value) : []))
const current = computed(() => gallery.value[Math.min(shot.value, gallery.value.length - 1)])
const currentSrc = computed(() => shot.value === 0 && selectedVariant.value?.imageUrl ? selectedVariant.value.imageUrl : current.value?.url)
function chooseVariant(index: number) { variant.value = index; shot.value = 0 }

// Kemiripan dihitung dengan skor yang sama dengan mesin rekomendasi, memakai profil frame ini sebagai acuan.
const similar = computed(() => {
  const f = frame.value
  if (!f) return []
  const budget = Math.max(0, BUDGETS.findIndex((b) => f.price >= b.min && f.price <= b.max))
  return publicFrames.value.filter((x) => x.id !== f.id)
    .map((x) => scoreFrame(x, { faceShape: f.faceShapes[0], usages: f.usage, style: f.style, color: f.color, budget }))
    .sort((a, b) => b.score - a.score).slice(0, 3)
})
const specs = computed(() => frame.value ? [
  { k: 'Lebar Lensa', v: frame.value.lensMm, u: 'mm', s: 'Diameter horisontal' },
  { k: 'Jarak Hidung', v: frame.value.bridgeMm, u: 'mm', s: 'Lebar bridge' },
  { k: 'Tangkai', v: frame.value.templeMm, u: 'mm', s: 'Panjang kuil' },
  { k: 'Bobot Bersih', v: frame.value.weightG, u: 'g', s: 'Ultra featherlight', brown: true },
] : [])
</script>

<template>
  <div class="container-page py-6">
    <nav class="text-xs text-muted" aria-label="Breadcrumb">
      <RouterLink to="/" class="hover:text-ink">Beranda</RouterLink> / <RouterLink to="/frames" class="hover:text-ink">Katalog Frame</RouterLink> / <span class="font-semibold text-ink">{{ frame?.name ?? 'Produk' }}</span>
    </nav>

    <LoadingState v-if="busy" class="mt-6" label="Memuat detail produk…" />
    <ErrorState v-else-if="failure" class="mt-6" :message="failure" @retry="load" />
    <EmptyState v-else-if="!frame" class="mt-6" title="Produk tidak tersedia" hint="Frame ini tidak ditemukan atau sedang tidak aktif."><BaseButton to="/frames">Lihat katalog</BaseButton></EmptyState>

    <div v-else class="mt-6 grid gap-8 lg:grid-cols-[1.25fr_1fr] lg:gap-10">
      <!-- Galeri -->
      <div>
        <div class="panel relative p-4 sm:p-6">
          <div class="flex flex-wrap gap-2"><span class="inline-flex items-center gap-1.5 rounded bg-sand px-2 py-1 text-[10px] font-semibold uppercase tracking-wider text-brown"><span class="h-1.5 w-1.5 rounded-full bg-brown" />Produk aktif</span><span class="rounded bg-sand px-2 py-1 font-mono text-[10px] font-semibold">SKU: {{ frame.sku }}</span></div>
          <div class="mt-4 aspect-[4/3] overflow-hidden rounded-lg"><SmartImage :src="currentSrc" :alt="`${frame.name} — ${selectedVariant?.name ?? current?.label ?? 'foto produk'}`" :shape="frame.shape" :color="selectedVariant?.hex ?? colorHex(frame.color)" /></div>
        </div>
        <div v-if="gallery.length > 1" class="mt-3 grid grid-cols-2 gap-3 sm:grid-cols-4">
          <button v-for="(g, i) in gallery" :key="g.slot" class="overflow-hidden rounded-lg bg-white p-1 text-left shadow-card transition" :class="shot === i ? 'ring-2 ring-ink' : 'opacity-80 hover:opacity-100'" :aria-label="g.label" :aria-pressed="shot === i" @click="shot = i">
            <div class="aspect-[4/3] overflow-hidden rounded"><SmartImage :src="g.thumbUrl" :alt="g.label" :shape="frame.shape" :color="colorHex(frame.color)" /></div>
            <span class="mt-1 block px-1 text-[10px] font-semibold uppercase tracking-wider text-muted">{{ g.label }}</span>
          </button>
        </div>
        <!-- <div class="mt-4 flex gap-3 rounded-xl bg-sand p-4 text-sm"><AppIcon name="truck" :size="20" class="mt-0.5" /><div><p class="font-semibold">Pengiriman aman ke seluruh Indonesia dari Balikpapan</p><p class="mt-1 text-muted">Termasuk proteksi asuransi pengiriman penuh, bubble wrap lapis tiga, dan segel tamper-evident untuk kacamata. Pesanan sebelum 15:00 WITA dikirim di hari yang sama.</p></div></div> -->
      </div>

      <!-- Info -->
      <div>
        <div class="flex items-start justify-between gap-3"><p class="eyebrow">{{ frame.brand }} Heritage</p><span class="rounded bg-sand px-2 py-1 font-mono text-[10px]">Seri Kolektor</span></div>
        <h1 class="mt-2 text-4xl leading-[1.1] sm:text-5xl">{{ frame.name }}</h1>
        <p class="mt-4 leading-relaxed text-muted">{{ frame.description }}</p>

        <div class="panel mt-6 p-5">
          <div class="flex items-center justify-between"><p class="caps">Harga retail eyeframe</p><span v-if="frame.stock > 0" class="rounded bg-sage px-2 py-1 font-mono text-[10px] font-semibold text-sageink">Tersedia {{ frame.stock }} Unit</span></div>
          <p class="mt-1 font-display text-4xl">{{ rupiah(frame.price) }}</p>
          <p class="mt-3 flex items-center gap-2 text-xs text-muted"><AppIcon name="check-circle" :size="15" />Termasuk <b class="text-ink">{{ frame.lensType }}</b> & box kulit magnetik.</p>
        </div>

        <div class="mt-4 flex gap-3 rounded-xl bg-sand p-5">
          <span class="grid h-10 w-10 shrink-0 place-items-center rounded-lg bg-white"><AppIcon name="face" :size="20" /></span>
          <div class="text-sm"><div class="flex flex-wrap justify-between gap-2"><p class="text-xs font-bold uppercase tracking-wider">Kesesuaian proporsi wajah</p></div>
            <p class="mt-1 text-muted">Paling cocok untuk wajah <b class="text-ink">{{ joinLabels(FACE_SHAPES, frame.faceShapes) }}</b>. Menyeimbangkan sudut dan lengkung siluet optik yang luwes.</p></div>
        </div>

        <div class="mt-6 flex items-center justify-between"><p class="text-xs font-bold uppercase tracking-wider">Pilihan varian warna:</p><p class="caps !text-brown">{{ selectedVariant?.name }}</p></div>
        <div class="mt-2 flex flex-wrap gap-2" role="radiogroup" aria-label="Varian warna">
          <button v-for="(v, i) in variants" :key="v.name" role="radio" :aria-checked="variant === i" class="inline-flex items-center gap-2 rounded-lg px-4 py-3 text-sm" :class="variant === i ? 'bg-white ring-2 ring-ink' : 'bg-sand hover:bg-stone/70'" @click="chooseVariant(i)"><span class="h-4 w-4 rounded-full border border-black/10" :style="{ background: v.hex }" />{{ v.name }}</button>
        </div>
        <p class="mt-2 text-xs text-muted">Bobot dan ukuran berlaku sama untuk semua varian. Foto khusus hanya tampil jika diatur pada varian tersebut.</p>

        <div class="panel mt-6 p-5">
          <div class="flex items-center justify-between"><p class="text-xs font-bold uppercase tracking-wider">Spesifikasi ukuran presisi (mm)</p><span class="font-mono text-[10px] text-muted">Standar ISO 8624</span></div>
          <div class="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-4">
            <div v-for="s in specs" :key="s.k" class="rounded-lg bg-sand px-2 py-3 text-center"><p class="text-xs text-muted">{{ s.k }}</p><p class="mt-1 font-mono text-2xl font-medium" :class="{ 'text-brown': s.brown }">{{ s.v }}<span class="text-xs">{{ s.u }}</span></p><p class="mt-1 text-[10px] text-muted">{{ s.s }}</p></div>
          </div>
        </div>

        <div class="mt-5 flex flex-col gap-3 sm:flex-row">
          <BaseButton v-if="frame.purchaseUrl" :href="frame.purchaseUrl" size="lg" caps class="flex-1"><AppIcon name="wallet" :size="16" />Beli produk online (checkout / WA)</BaseButton>
          <p v-else class="flex-1 rounded-lg bg-sand px-4 py-4 text-sm text-muted">Tautan pembelian belum tersedia untuk frame ini.</p>
          <BaseButton to="/frames" variant="secondary" size="lg"><AppIcon name="arrow-left" :size="16" />Katalog</BaseButton>
        </div>
      </div>
    </div>
  </div>

  <section v-if="frame && similar.length" class="mt-14 bg-sand/60 py-14">
    <div class="container-page">
      <div class="flex flex-col gap-3 md:flex-row md:items-end md:justify-between">
        <div><p class="eyebrow">Kurasi terkait</p><h2 class="mt-2 text-3xl sm:text-4xl">Frame Serupa yang Mungkin Anda Sukai</h2></div>
        <p class="max-w-sm text-sm text-muted">Pilihan dengan proporsi dan karakter mendekati {{ frame.name }}.</p>
      </div>
      <div class="mt-8 grid gap-5 md:grid-cols-3">
        <article v-for="r in similar" :key="r.frame.id" class="panel p-5">
          <div class="flex items-center justify-between"><span class="rounded bg-sand px-2 py-1 font-mono text-[10px] font-semibold uppercase">{{ r.frame.material }}</span><span class="font-mono text-[11px] font-semibold text-brown">{{ r.score }}% Cocok</span></div>
          <div class="mt-4 aspect-[4/3] overflow-hidden rounded-lg"><SmartImage :src="mainImage(r.frame, true)" :alt="r.frame.name" :shape="r.frame.shape" :color="colorHex(r.frame.color)" /></div>
          <p class="mt-5 text-[11px] font-semibold uppercase tracking-wider text-muted">{{ r.frame.brand }}</p>
          <h3 class="mt-1 text-xl font-semibold">{{ r.frame.name }}</h3>
          <p class="mt-1 line-clamp-2 text-xs leading-relaxed text-muted">{{ r.frame.subtitle }}</p>
          <div class="mt-4 flex items-center justify-between"><span class="font-display text-xl">{{ rupiah(r.frame.price) }}</span><RouterLink :to="`/frames/${r.frame.id}`" class="rounded bg-sand px-3 py-2 font-mono text-[11px] font-medium hover:bg-stone">Lihat Detail</RouterLink></div>
        </article>
      </div>
    </div>
  </section>
</template>
