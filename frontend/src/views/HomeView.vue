<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import AppIcon from '@/components/ui/AppIcon.vue'
import ErrorState from '@/components/ui/ErrorState.vue'
import LoadingState from '@/components/ui/LoadingState.vue'
import SmartImage from '@/components/ui/SmartImage.vue'
import FeaturedCard from '@/components/product/FeaturedCard.vue'
import { colorHex } from '@/data/categories'
import { mainImage } from '@/data/format'
import { recommend } from '@/services/recommend'
import { useFrames } from '@/stores/framesStore'
import type { FaceShape } from '@/types'

const { publicFrames, loading, error, loadPublic } = useFrames()
onMounted(loadPublic)
const featured = computed(() => publicFrames.value.filter((f) => f.featured).slice(0, 4))

const steps = [
  { icon: 'camera', title: 'Unggah Foto Wajah', text: 'Ambil foto langsung atau unggah foto selfie Anda. Sistem mendeteksi proporsi rahang, tulang pipi, dan lebar dahi secara instan.' },
  { icon: 'sliders', title: 'Tentukan Gaya & Kebutuhan', text: 'Pilih gaya tampilan favorit Anda: formal minimalis, kasual klasik, atau modern. Tentukan pilihan lensa dan preferensi bobot frame.' },
  { icon: 'check-circle', title: 'Dapatkan Rekomendasi Akurat', text: 'Terima daftar kacamata pilihan terbaik yang cocok dengan kontur wajah Anda, lengkap dengan rincian ukuran dan panduan pemilihan lensa.' },
]
const why = [
  { icon: 'scan', title: 'Kecocokan Proporsi Wajah', text: 'Ukuran lebar jembatan hidung dan posisi pelipis dihitung dengan teliti agar frame seimbang dan tidak mudah merosot saat beraktivitas.', tag: 'Keseimbangan pas' },
  { icon: 'gem', title: 'Kualitas Material Terjamin', text: 'Setiap frame dibuat dari asetat bio ramah kulit dan titanium murni yang tahan lama, ringan di wajah, serta tidak menyebabkan alergi.', tag: 'Material pilihan' },
  { icon: 'bars', title: 'Skor Rekomendasi Transparan', text: 'Tanpa titipan promosi merek. Rekomendasi didasarkan murni pada parameter kenyamanan dan keserasian bentuk wajah Anda.', tag: 'Transparan & objektif' },
]

const simShapes: { value: FaceShape; label: string; title: string }[] = [
  { value: 'oval', label: 'Wajah Oval', title: 'Wajah Oval' },
  { value: 'lonjong', label: 'Wajah Lonjong', title: 'Wajah Lonjong' },
  { value: 'kotak', label: 'Wajah Persegi (Kotak)', title: 'Wajah Persegi' },
  { value: 'hati', label: 'Wajah Hati (Segitiga)', title: 'Wajah Hati' },
]
const simShape = ref<FaceShape>('oval')
const sim = computed(() =>
  recommend(publicFrames.value, { faceShape: simShape.value, usages: ['harian', 'kantor'], style: 'minimalis', color: 'emas', budget: 3 })[0],
)
</script>

<template>
  <!-- Hero -->
  <section class="bg-gradient-to-br from-canvas via-canvas to-peach/25">
    <div class="container-page grid items-center gap-10 py-10 lg:grid-cols-[1.1fr_1fr] lg:gap-16 lg:py-16">
      <div>
        <div class="flex flex-wrap items-center gap-2">
          <span class="rounded border border-line bg-white/60 px-2 py-1 text-[10px] font-semibold uppercase tracking-[0.12em]">Studio optik digital</span>
          <span class="inline-flex items-center gap-1.5 rounded bg-sage px-2 py-1 text-[10px] font-semibold uppercase tracking-[0.12em] text-sageink"><span class="h-1.5 w-1.5 rounded-full bg-sageink" />Rekomendasi presisi</span>
        </div>
        <h1 class="mt-6 text-[40px] leading-[1.05] sm:text-5xl lg:text-[56px]">Temukan Kacamata <em class="text-brown">yang Sempurna untuk Wajah Anda.</em></h1>
        <p class="mt-5 max-w-md text-base leading-relaxed text-muted">Rekomendasi kacamata presisi berdasarkan bentuk wajah, gaya hidup, dan anggaran Anda.</p>
        <div class="mt-8 flex flex-col gap-3 sm:flex-row">
          <BaseButton to="/advisor" size="lg">Mulai Cari Kacamata <AppIcon name="arrow-right" :size="16" /></BaseButton>
          <BaseButton to="/frames" variant="secondary" size="lg">Lihat Koleksi</BaseButton>
        </div>
        <dl class="mt-10 grid grid-cols-3 gap-4 sm:max-w-md">
          <div v-for="s in [{ t: 'Geometri', s: 'Analisis wajah' }, { t: 'Terkurasi', s: 'Koleksi pilihan' }, { t: 'Presisi', s: 'Ukuran & kenyamanan' }]" :key="s.t">
            <dt class="font-display text-xl sm:text-2xl">{{ s.t }}</dt><dd class="caps mt-1 !text-[10px]">{{ s.s }}</dd>
          </div>
        </dl>
      </div>

      <div class="relative mx-auto w-full max-w-md lg:max-w-none">
        <div class="relative aspect-[4/5] overflow-hidden rounded-2xl shadow-card">
          <SmartImage src="/images/hero-portrait.jpg" alt="Model mengenakan kacamata" shape="round" color="#8A8579" />
          <div class="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/75 to-transparent p-5 pt-16 text-white">
            <div class="flex items-end justify-between gap-3">
              <div>
                <p class="text-[10px] uppercase tracking-[0.14em] text-white/70">Rekomendasi utama</p>
                <p class="font-display text-xl">Matte Titanium Hexagon</p>
                <p class="mt-1 text-xs text-white/70">PD: 63.5mm · Bridge: Pas · Wajah Oval</p>
              </div>
              <span class="shrink-0 rounded bg-white/90 px-2 py-1 font-mono text-[10px] font-semibold text-ink">99.2% Kecocokan</span>
            </div>
          </div>
        </div>
        <div class="panel absolute -left-2 bottom-24 hidden max-w-[260px] items-center gap-3 p-3 sm:flex lg:-left-10">
          <span class="grid h-10 w-10 shrink-0 place-items-center rounded-lg bg-peach"><AppIcon name="ruler" /></span>
          <div><p class="text-sm font-semibold">Penyetelan Presisi</p><p class="text-[11px] leading-snug text-muted">Disesuaikan dengan jembatan hidung & jarak pupil</p></div>
        </div>
      </div>
    </div>
  </section>

  <!-- Cara kerja -->
  <section class="container-page py-16">
    <div class="flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
      <div><p class="eyebrow">Cara kerja</p><h2 class="mt-2 text-3xl sm:text-4xl">Tiga Langkah Mudah</h2></div>
      <p class="max-w-xs text-sm text-muted">Sistem cerdas yang mengombinasikan geometri wajah dan preferensi pribadi untuk hasil akurat dan nyaman.</p>
    </div>
    <ol class="mt-8 grid gap-5 md:grid-cols-3">
      <li v-for="(s, i) in steps" :key="s.title" class="flex flex-col rounded-2xl bg-sand p-6">
        <div class="flex items-center justify-between"><span class="caps !text-[10px]">Langkah · 0{{ i + 1 }}</span><span class="grid h-8 w-8 place-items-center rounded-lg bg-stone/70"><AppIcon :name="s.icon" :size="15" /></span></div>
        <h3 class="mt-5 text-2xl">{{ s.title }}</h3>
        <p class="mt-2 text-sm leading-relaxed text-muted">{{ s.text }}</p>
        <div class="mt-auto pt-6">
          <div v-if="i === 0" class="grid grid-cols-2 rounded-lg bg-stone/50 py-3 text-center">
            <div class="border-r border-stone"><p class="caps !text-[9px]">Deteksi bentuk</p><p class="font-display text-lg">Otomatis</p></div>
            <div><p class="caps !text-[9px]">Privasi</p><p class="font-display text-lg">Aman 100%</p></div>
          </div>
          <div v-else-if="i === 1" class="flex flex-wrap gap-2"><span class="rounded bg-ink px-2 py-1 font-mono text-[10px] font-semibold text-white">Minimalis</span><span class="rounded bg-stone/60 px-2 py-1 font-mono text-[10px]">Titanium Ringan</span><span class="rounded bg-stone/60 px-2 py-1 font-mono text-[10px]">Asetat Klasik</span></div>
          <div v-else class="flex items-center justify-between rounded-lg bg-peach/40 px-3 py-2.5 text-xs"><span class="inline-flex items-center gap-1.5"><AppIcon name="star" :size="14" />Tingkat Keselarasan</span><span class="font-display text-base text-brown">Sangat Sesuai</span></div>
        </div>
      </li>
    </ol>
  </section>

  <!-- Koleksi pilihan -->
  <section class="bg-sand/50 py-16">
    <div class="container-page">
      <div class="flex flex-col gap-3 md:flex-row md:items-end md:justify-between">
        <div><p class="eyebrow">Koleksi unggulan</p><h2 class="mt-2 text-3xl sm:text-4xl">Koleksi Pilihan</h2></div>
        <p class="flex flex-wrap items-center gap-3 text-xs text-muted">Tersedia coba virtual & konsultasi <RouterLink to="/frames" class="inline-flex items-center gap-1 font-semibold text-brown hover:underline">Lihat Semua Koleksi <AppIcon name="chevron-right" :size="13" /></RouterLink></p>
      </div>
      <ErrorState v-if="error" class="mt-8" :message="error" @retry="loadPublic" />
      <LoadingState v-else-if="loading && !featured.length" label="Memuat koleksi…" />
      <div v-else class="mt-8 grid grid-cols-1 gap-5 min-[560px]:grid-cols-2 lg:grid-cols-4">
        <FeaturedCard v-for="f in featured" :key="f.id" :frame="f" />
      </div>
    </div>
  </section>

  <!-- Mengapa memilih kami -->
  <section class="bg-stone/40 py-16">
    <div class="container-page">
      <p class="eyebrow">Keunggulan layanan</p>
      <h2 class="mt-2 text-3xl sm:text-4xl">Mengapa Memilih Kami?</h2>
      <p class="mt-3 max-w-xl text-sm leading-relaxed text-muted">Membeli kacamata sering kali berujung pada rasa tidak pas, melorot di hidung, atau tampak kaku di wajah. Kami hadir memberikan solusi pemilihan frame yang tepat sejak awal.</p>
      <div class="mt-8 grid gap-5 md:grid-cols-3">
        <div v-for="w in why" :key="w.title" class="panel flex flex-col p-6">
          <span class="grid h-11 w-11 place-items-center rounded-lg bg-sand"><AppIcon :name="w.icon" :size="20" /></span>
          <h3 class="mt-5 text-2xl">{{ w.title }}</h3>
          <p class="mt-2 text-sm leading-relaxed text-muted">{{ w.text }}</p>
          <p class="eyebrow mt-auto inline-flex items-center gap-1.5 pt-6">{{ w.tag }} <AppIcon name="check" :size="12" /></p>
        </div>
      </div>
    </div>
  </section>

  <!-- Simulator -->
  <section class="bg-ink py-16 text-white">
    <div class="container-page grid items-center gap-10 lg:grid-cols-2">
      <div>
        <span class="inline-block rounded bg-white/10 px-2 py-1 text-[10px] font-semibold uppercase tracking-[0.12em]">Simulasi interaktif</span>
        <h2 class="mt-5 text-3xl text-white sm:text-4xl">Coba Simulator Bentuk Wajah</h2>
        <p class="mt-4 max-w-md text-sm leading-relaxed text-white/65">Pilih tipe bentuk wajah di bawah ini untuk melihat contoh penyesuaian model kacamata yang paling ideal secara otomatis.</p>
        <div class="mt-6 flex flex-wrap gap-2" role="radiogroup" aria-label="Bentuk wajah">
          <button v-for="s in simShapes" :key="s.value" role="radio" :aria-checked="simShape === s.value" class="rounded px-3 py-2 text-xs font-medium transition-colors" :class="simShape === s.value ? 'bg-white text-ink' : 'bg-white/10 text-white hover:bg-white/20'" @click="simShape = s.value">{{ s.label }}</button>
        </div>
        <BaseButton to="/advisor" variant="peach" size="lg" class="mt-8">Mulai Analisis Wajah <AppIcon name="arrow-right" :size="16" /></BaseButton>
      </div>
      <div v-if="sim" class="rounded-2xl bg-white p-4 text-ink sm:p-5">
        <div class="flex items-center justify-between text-[10px] font-semibold uppercase tracking-[0.12em]">
          <span class="inline-flex items-center gap-2"><span class="h-2 w-2 rounded-full bg-brown" />Simulasi: {{ simShapes.find((s) => s.value === simShape)?.title }}</span>
          <span class="rounded bg-sage px-2 py-1 font-mono text-sageink">{{ sim.score }}% Cocok</span>
        </div>
        <div class="mt-3 aspect-[16/9] overflow-hidden rounded-lg bg-sand"><SmartImage :src="mainImage(sim.frame)" :alt="sim.frame.name" :shape="sim.frame.shape" :color="colorHex(sim.frame.color)" /></div>
        <h3 class="mt-4 text-2xl">{{ sim.frame.name }}</h3>
        <p class="mt-1 text-xs leading-relaxed text-muted">{{ sim.frame.description }}</p>
        <div class="mt-4 grid grid-cols-2 gap-2">
          <div class="rounded bg-sand px-3 py-2"><p class="caps !text-[9px] !text-brown">Jembatan hidung</p><p class="text-sm font-medium">{{ sim.frame.bridgeType }}</p></div>
          <div class="rounded bg-sand px-3 py-2"><p class="caps !text-[9px] !text-brown">Bobot frame</p><p class="text-sm font-medium">{{ sim.frame.weightG }} gram</p></div>
        </div>
      </div>
    </div>
  </section>

  <!-- Komitmen -->
  <section class="container-page grid items-center gap-8 py-16 lg:grid-cols-[1fr_1.2fr]">
    <div>
      <p class="eyebrow">Komitmen kami</p>
      <h2 class="mt-2 text-3xl sm:text-4xl">Kenyamanan Anda Adalah Prioritas Utama.</h2>
      <p class="mt-4 max-w-md text-sm leading-relaxed text-muted">Kami menggabungkan kurasi bingkai berkualitas tinggi dengan sistem pengukuran wajah yang ramah dan mudah digunakan siapa saja.</p>
      <p class="mt-5 flex flex-wrap gap-x-6 gap-y-2 text-[11px] font-semibold uppercase tracking-wider"><span class="inline-flex items-center gap-1.5"><AppIcon name="lock" :size="14" />Privasi terjamin</span><span class="inline-flex items-center gap-1.5"><AppIcon name="check-circle" :size="14" />Kualitas optik standar</span></p>
    </div>
    <div class="grid gap-4 sm:grid-cols-2">
      <div class="panel p-6"><h3 class="text-2xl">Standar Optik</h3><p class="mt-2 text-xs leading-relaxed text-muted">Lensa berkualitas dengan lapisan anti radiasi & gores</p></div>
      <div class="panel p-6"><h3 class="text-2xl">Privasi Aman</h3><p class="mt-2 text-xs leading-relaxed text-muted">Foto wajah tidak disimpan di server</p></div>
    </div>
  </section>
</template>
