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
import { USE_API } from '@/services/api'
import { useFrames } from '@/stores/framesStore'
import type { FaceShape } from '@/types'

const { publicFrames, loading, error, loadPublic } = useFrames()
onMounted(loadPublic)
const featured = computed(() => publicFrames.value.filter((f) => f.featured).slice(0, 4))

const steps = [
  { icon: 'camera', title: 'Unggah Foto Wajah', text: 'Unggah foto atau pilih contoh untuk memperkirakan bentuk wajah.' },
  { icon: 'sliders', title: 'Tentukan Preferensi', text: 'Pilih gaya, aktivitas, warna, dan kisaran anggaran.' },
  { icon: 'check-circle', title: 'Lihat Rekomendasi', text: 'Bandingkan frame dan alasan kecocokannya.' },
]
const why = [
  { icon: 'scan', title: 'Sesuai Preferensi', text: 'Bentuk wajah, aktivitas, gaya, warna, dan anggaran ikut menentukan rekomendasi.' },
  { icon: 'gem', title: 'Info Produk Jelas', text: 'Bandingkan material, ukuran, bobot, dan harga sebelum memilih.' },
  { icon: 'bars', title: 'Skor Terbuka', text: 'Lihat rincian parameter yang membentuk skor setiap rekomendasi.' },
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
  <section class="border-b border-line bg-gradient-to-br from-sand via-canvas to-peach/30 lg:min-h-[calc(100svh-4.5rem)]">
    <div class="container-page grid items-center gap-10 py-10 lg:min-h-[calc(100svh-4.5rem)] lg:grid-cols-[1.1fr_1fr] lg:gap-16 lg:py-8">
      <div>
        <div class="flex flex-wrap items-center gap-2">
          <span class="rounded border border-line bg-white/60 px-2 py-1 text-[10px] font-semibold uppercase tracking-[0.12em]">Studio optik digital</span>
          <span class="inline-flex items-center gap-1.5 rounded bg-sage px-2 py-1 text-[10px] font-semibold uppercase tracking-[0.12em] text-sageink"><span class="h-1.5 w-1.5 rounded-full bg-sageink" />Rekomendasi personal</span>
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

      <div class="relative mx-auto w-full max-w-md lg:max-w-[24rem]">
        <div class="relative aspect-[4/5] overflow-hidden rounded-2xl shadow-card">
          <SmartImage src="/images/hero-portrait.jpg" alt="Model mengenakan kacamata" shape="round" color="#8A8579" />
          <div v-if="sim" class="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/75 to-transparent p-5 pt-16 text-white">
            <div class="flex items-end justify-between gap-3">
              <div>
                <p class="text-[10px] uppercase tracking-[0.14em] text-white/70">Contoh rekomendasi</p>
                <p class="font-display text-xl">{{ sim.frame.name }}</p>
                <p class="mt-1 text-xs text-white/70">{{ sim.frame.brand }} · {{ sim.frame.weightG }} g · {{ sim.frame.shapeLabel }}</p>
              </div>
              <span class="shrink-0 rounded bg-white/90 px-2 py-1 font-mono text-[10px] font-semibold text-ink">{{ sim.score }}% Cocok</span>
            </div>
          </div>
        </div>
        <div class="panel absolute -left-2 bottom-24 hidden max-w-[260px] items-center gap-3 p-3 sm:flex lg:-left-10">
          <span class="grid h-10 w-10 shrink-0 place-items-center rounded-lg bg-peach"><AppIcon name="ruler" /></span>
          <div><p class="text-sm font-semibold">Rekomendasi Personal</p><p class="text-[11px] leading-snug text-muted">Berdasarkan bentuk wajah dan preferensi Anda</p></div>
        </div>
      </div>
    </div>
  </section>

  <!-- Paket -->
  <section class="border-b border-line bg-white py-10 sm:py-12">
    <div class="container-page flex flex-col gap-6 rounded-2xl bg-sand p-6 sm:flex-row sm:items-center sm:justify-between sm:p-8">
      <div>
        <p class="eyebrow">Pilih akses yang sesuai</p>
        <h2 class="mt-2 text-2xl sm:text-3xl">Mulai gratis, lanjutkan dengan PRO</h2>
        <p class="mt-2 max-w-2xl text-sm leading-relaxed text-muted">Free mencakup 2 konsultasi per bulan. PRO membuka konsultasi tanpa batas, penyesuaian kombinasi gaya, dan laporan PDF.</p>
      </div>
      <div class="flex shrink-0 flex-col gap-2 sm:items-end">
        <p class="font-semibold">PRO · Rp25.000 / 30 hari</p>
        <BaseButton to="/plans" variant="secondary">Bandingkan paket <AppIcon name="arrow-right" :size="15" /></BaseButton>
      </div>
    </div>
  </section>

  <!-- Cara kerja -->
  <section class="border-b border-line bg-sand py-14 sm:py-16">
    <div class="container-page">
      <div class="flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
        <div><p class="eyebrow">Cara kerja</p><h2 class="mt-2 text-3xl sm:text-4xl">Tiga Langkah Mudah</h2></div>
        <p class="max-w-xs text-sm text-muted">Mulai dari foto, atur preferensi, lalu bandingkan rekomendasinya.</p>
      </div>
      <ol class="mt-8 grid gap-5 md:grid-cols-3">
        <li v-for="(s, i) in steps" :key="s.title" class="panel flex flex-col p-6">
          <div class="flex items-center justify-between"><span class="caps !text-[10px]">Langkah · 0{{ i + 1 }}</span><span class="grid h-8 w-8 place-items-center rounded-lg bg-peach/60"><AppIcon :name="s.icon" :size="15" /></span></div>
          <h3 class="mt-5 text-2xl">{{ s.title }}</h3>
          <p class="mt-2 text-sm leading-relaxed text-muted">{{ s.text }}</p>
        </li>
      </ol>
    </div>
  </section>

  <!-- Koleksi pilihan -->
  <section class="border-b border-line bg-sand py-14 sm:py-16">
    <div class="container-page">
      <div class="flex flex-col gap-3 md:flex-row md:items-end md:justify-between">
        <div><p class="eyebrow">Koleksi unggulan</p><h2 class="mt-2 text-3xl sm:text-4xl">Koleksi Pilihan</h2></div>
        <p class="flex flex-wrap items-center gap-3 text-xs text-muted">Koleksi pilihan & rekomendasi personal <RouterLink to="/frames" class="inline-flex items-center gap-1 font-semibold text-brown hover:underline">Lihat Semua Koleksi <AppIcon name="chevron-right" :size="13" /></RouterLink></p>
      </div>
      <ErrorState v-if="error" class="mt-8" :message="error" @retry="loadPublic" />
      <LoadingState v-else-if="loading && !featured.length" label="Memuat koleksi…" />
      <div v-else class="mt-8 grid grid-cols-1 gap-5 min-[560px]:grid-cols-2 lg:grid-cols-4">
        <FeaturedCard v-for="f in featured" :key="f.id" :frame="f" />
      </div>
    </div>
  </section>

  <!-- Mengapa memilih kami -->
  <section class="bg-peach/20 py-14 sm:py-16">
    <div class="container-page">
      <p class="eyebrow">Keunggulan layanan</p>
      <h2 class="mt-2 text-3xl sm:text-4xl">Mengapa Memilih Kami?</h2>
      <p class="mt-3 max-w-xl text-sm leading-relaxed text-muted">Membeli kacamata sering kali berujung pada rasa tidak pas, melorot di hidung, atau tampak kaku di wajah. Kami hadir memberikan solusi pemilihan frame yang tepat sejak awal.</p>
      <div class="mt-8 grid gap-5 md:grid-cols-3">
        <div v-for="w in why" :key="w.title" class="panel flex flex-col p-6">
          <span class="grid h-11 w-11 place-items-center rounded-lg bg-sand"><AppIcon :name="w.icon" :size="20" /></span>
          <h3 class="mt-5 text-2xl">{{ w.title }}</h3>
          <p class="mt-2 text-sm leading-relaxed text-muted">{{ w.text }}</p>
        </div>
      </div>
    </div>
  </section>

  <!-- Simulator -->
  <section class="bg-ink py-14 text-white sm:py-16">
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
        <p class="mt-1 text-xs leading-relaxed text-muted">{{ sim.frame.subtitle }}</p>
        <div class="mt-4 grid grid-cols-2 gap-2">
          <div class="rounded bg-sand px-3 py-2"><p class="caps !text-[9px] !text-brown">Jembatan hidung</p><p class="text-sm font-medium">{{ sim.frame.bridgeType }}</p></div>
          <div class="rounded bg-sand px-3 py-2"><p class="caps !text-[9px] !text-brown">Bobot frame</p><p class="text-sm font-medium">{{ sim.frame.weightG }} gram</p></div>
        </div>
      </div>
    </div>
  </section>

  <!-- Komitmen -->
  <section class="container-page grid items-center gap-8 py-14 sm:py-16 lg:grid-cols-[1fr_1.2fr]">
    <div>
      <p class="eyebrow">Komitmen kami</p>
      <h2 class="mt-2 text-3xl sm:text-4xl">Pilih Frame dengan Lebih Yakin.</h2>
      <p class="mt-4 max-w-md text-sm leading-relaxed text-muted">Bandingkan rekomendasi berdasarkan bentuk wajah dan preferensi, lalu periksa ukuran serta informasi produk sebelum memilih.</p>
    </div>
    <div class="grid gap-4 sm:grid-cols-2">
      <div class="panel p-6"><h3 class="text-2xl">Info Produk</h3><p class="mt-2 text-xs leading-relaxed text-muted">Bandingkan material, ukuran, bobot, dan jenis lensa sebelum memilih.</p></div>
      <div class="panel p-6"><h3 class="text-2xl">Privasi Foto</h3><p class="mt-2 text-xs leading-relaxed text-muted">{{ USE_API ? 'Foto dikirim untuk analisis bentuk wajah dan tidak disimpan.' : 'Foto diproses di peramban dan tidak dikirim ke server.' }}</p></div>
    </div>
  </section>
</template>
