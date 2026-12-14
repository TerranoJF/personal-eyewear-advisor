<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import AppIcon from '@/components/ui/AppIcon.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import SmartImage from '@/components/ui/SmartImage.vue'
import PhotoDropzone from '@/components/advisor/PhotoDropzone.vue'
import { SAMPLE_MODELS, useAdvisor } from '@/composables/useAdvisor'
import { BUDGETS, COLORS, FACE_SHAPES, STYLES, USAGES } from '@/data/categories'
import { USE_API } from '@/services/api'
import { useUserAuth } from '@/services/userAuth'
import { WEIGHTS } from '@/services/recommend'
import type { PartKey, Style } from '@/types'

const router = useRouter()
const adv = useAdvisor()
const auth = useUserAuth()
const { state } = adv
const busy = ref(false)
const errorMsg = ref('')
onMounted(() => {
  void auth.restore().then(() => {
    if (!adv.isPro.value) void adv.refreshFreeUsage()
  })
})
watch(adv.isPro, (isPro) => {
  if (!isPro && auth.ready.value) void adv.refreshFreeUsage()
})

async function submit() {
  if (!adv.complete.value) return
  busy.value = true
  errorMsg.value = ''
  const ok = await adv.calculate()
  busy.value = false
  if (!ok) { errorMsg.value = adv.error.value || 'Gagal menghitung rekomendasi.'; return }
  router.push({ name: 'advisor-results' })
}

const weightItems: { key: PartKey; label: string; color: string }[] = [
  { key: 'face', label: 'Kecocokan wajah', color: 'bg-ink' },
  { key: 'style', label: 'Gaya frame', color: 'bg-ink' },
  { key: 'usage', label: 'Penggunaan', color: 'bg-brown' },
  { key: 'budget', label: 'Anggaran', color: 'bg-brown' },
  { key: 'color', label: 'Warna', color: 'bg-muted' },
]
const maxWeight = Math.max(...Object.values(WEIGHTS))
const weights = weightItems.map(({ key, ...item }) => ({
  ...item,
  value: WEIGHTS[key],
  width: maxWeight > 0 ? (WEIGHTS[key] / maxWeight) * 100 : 0,
}))
const tabs = [
  { n: '01', t: 'Bentuk wajah', done: () => adv.faceDone.value },
  { n: '02', t: 'Preferensi gaya', done: () => adv.prefsDone.value },
  { n: '03', t: 'Rekomendasi', done: () => false },
]
const STYLE_IMAGES: Record<Style, string> = {
  minimalis: '/images/frames/Minimalis.jpeg',
  klasik: '/images/frames/Klasik.jpeg',
  modern: '/images/frames/Modern.jpeg',
  vintage: '/images/frames/Vintage.jpeg',
  bold: '/images/frames/Bold.jpeg',
  elegan: '/images/frames/Elegan.jpeg',
}
</script>

<template>
  <div class="container-page py-8">
    <p class="eyebrow">Geometri wajah & panduan gaya</p>
    <div class="mt-2 flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
      <div><h1 class="text-4xl sm:text-5xl">Konsultasi Pemilihan Frame</h1><p class="mt-3 text-sm text-muted">Unggah foto untuk deteksi otomatis atau pilih bentuk wajah secara manual, lalu tentukan preferensi Anda.</p></div>
      <div class="flex items-center gap-4"><div class="text-right"><p class="caps !text-[10px]">Tahap konsultasi</p><p class="font-medium">Tahap {{ adv.stepsDone.value }} dari 2 Selesai</p></div><span class="grid h-12 w-12 place-items-center rounded-lg bg-sand font-display text-lg">{{ adv.progress.value }}%</span></div>
    </div>

    <ol class="mt-6 grid grid-cols-3 gap-3" aria-label="Langkah konsultasi">
      <li v-for="(t, i) in tabs" :key="t.n">
        <div class="h-0.5 rounded-full" :class="t.done() ? 'bg-ink' : i === adv.stepsDone.value ? 'bg-brown' : 'bg-stone'" />
        <p class="mt-2 flex flex-wrap items-center justify-between gap-x-2 text-[10px] font-semibold uppercase tracking-wider"><span :class="t.done() || i === adv.stepsDone.value ? '' : 'text-muted'">{{ t.n }} {{ t.t }}</span><span class="font-normal normal-case text-muted">{{ t.done() ? 'Selesai' : i === adv.stepsDone.value ? 'Aktif' : 'Menunggu' }}</span></p>
      </li>
    </ol>

    <div class="mt-8 grid gap-6 lg:grid-cols-[1fr_340px]">
      <div class="space-y-6">
        <!-- Foto -->
        <section class="panel p-5 sm:p-8">
          <div class="flex flex-wrap items-center justify-between gap-2"><span class="inline-flex items-center gap-1.5 rounded bg-sand px-2 py-1 text-[10px] font-semibold uppercase tracking-wider"><AppIcon name="scan" :size="12" />Geometri wajah</span><span class="inline-flex items-center gap-1.5 rounded bg-sage px-2 py-1 text-[10px] font-semibold uppercase tracking-wider text-sageink"><span class="h-1.5 w-1.5 rounded-full bg-sageink" />Privasi terjaga</span></div>
          <h2 class="mt-3 text-3xl">Foto Wajah (Opsional)</h2>
          <p class="mt-1 max-w-lg text-sm text-muted">{{ USE_API ? 'Unggah foto untuk deteksi otomatis, atau lewati foto dan pilih bentuk wajah manual. Foto yang diunggah diproses di memori server lalu dibuang.' : 'Foto opsional untuk pratinjau. Anda bisa langsung memilih bentuk wajah secara manual.' }}</p>

          <div class="mt-6 grid gap-5 md:grid-cols-2">
            <div>
              <PhotoDropzone @picked="adv.setPhoto" />
              <p v-if="adv.face.status === 'rejected'" class="mt-3 rounded-lg bg-danger/10 px-3 py-2.5 text-sm text-danger" role="alert">{{ adv.face.message }}</p>
              <p class="caps mt-5">Contoh model wajah</p>
              <div class="mt-2 grid grid-cols-2 gap-2">
                <button v-for="m in SAMPLE_MODELS" :key="m.key" class="flex items-center justify-between gap-2 rounded-lg bg-sand px-3 py-2.5 text-left text-xs hover:bg-stone" :aria-pressed="state.sample === m.src" @click="adv.useSample(m.key)">{{ m.label }}<span class="grid h-4 w-4 place-items-center rounded-full border" :class="state.sample === m.src ? 'border-ink bg-ink text-white' : 'border-stone'"><AppIcon v-if="state.sample === m.src" name="check" :size="10" /></span></button>
              </div>
              <p class="mt-4 flex gap-2 rounded-lg bg-sand px-3 py-2.5 text-xs text-muted"><AppIcon name="lock" :size="14" class="mt-0.5" />{{ USE_API ? 'Foto diproses di memori server hanya saat analisis dan tidak disimpan.' : 'Foto hanya diproses sementara di browser dan tidak disimpan di server.' }}</p>
            </div>

            <div class="rounded-xl bg-sand p-3">
              <div class="relative aspect-[4/5] overflow-hidden rounded-lg bg-stone">
                <SmartImage v-if="adv.previewSrc.value" :src="adv.previewSrc.value" alt="Pratinjau foto wajah" shape="round" />
                <div v-else class="grid h-full place-items-center px-8 text-center text-sm text-muted">Belum ada foto. Anda bisa mengunggah foto, memilih contoh model, atau langsung pilih bentuk wajah manual.</div>
                <span v-if="adv.previewSrc.value" class="absolute left-3 top-3 inline-flex items-center gap-1.5 rounded bg-black/70 px-2 py-1 text-[10px] font-semibold uppercase tracking-wider text-white"><span class="h-1.5 w-1.5 rounded-full bg-peach" />Pratinjau foto</span>
                <div v-if="adv.face.status === 'analyzing'" class="absolute inset-0 grid place-items-center bg-black/45 text-sm font-medium text-white" role="status"><span class="flex items-center gap-2"><span class="h-4 w-4 animate-spin rounded-full border-2 border-white/40 border-t-white" />Menganalisis wajah…</span></div>
                <button v-if="adv.previewSrc.value" class="absolute right-3 top-3 grid h-7 w-7 place-items-center rounded-full bg-white/90" aria-label="Hapus foto" @click="adv.clearPhoto"><AppIcon name="x" :size="14" /></button>
              </div>
              <div class="mt-3 rounded-lg bg-white p-3">
                <p class="caps !text-[10px]">Bentuk wajah</p>
                <div class="mt-2 flex flex-wrap gap-1.5" role="radiogroup" aria-label="Bentuk wajah">
                  <button v-for="s in FACE_SHAPES" :key="s.value" role="radio" :aria-checked="state.faceShape === s.value" class="chip !px-3 !py-1.5" :class="{ 'chip-on': state.faceShape === s.value }" @click="adv.chooseShape(s.value)">{{ s.label }}</button>
                </div>
                <template v-if="adv.face.status === 'done' && adv.face.auto">
                  <p class="mt-2 text-xs"><b>Terdeteksi otomatis:</b> {{ FACE_SHAPES.find((s) => s.value === state.faceShape)?.long }} <span class="font-mono text-muted">· keyakinan {{ Math.round(adv.face.confidence * 100) }}%</span></p>
                  <p v-if="adv.face.ambiguous && adv.face.runnerUp" class="mt-1 text-[11px] leading-snug text-brown-dark">Hasil hampir seimbang dengan wajah {{ FACE_SHAPES.find((s) => s.value === adv.face.runnerUp)?.long }}. Pilih yang paling mirip dengan Anda.</p>
                  <p v-else-if="adv.face.low" class="mt-1 text-[11px] leading-snug text-brown-dark">Keyakinan rendah. Periksa hasilnya, pilih bentuk wajah manual, atau gunakan foto yang lebih jelas.</p>
                  <ul v-if="adv.face.warnings.length" class="mt-1 list-disc space-y-0.5 pl-4 text-[11px] leading-snug text-muted"><li v-for="w in adv.face.warnings" :key="w">{{ w }}</li></ul>
                  <button class="mt-1 text-[11px] font-semibold uppercase tracking-wider text-brown hover:underline" @click="adv.reanalyze">Analisis ulang</button>
                </template>
                <p v-else-if="adv.face.status === 'analyzing'" class="mt-2 text-[11px] text-muted">Menganalisis bentuk wajah…</p>
                <p v-else-if="adv.face.status === 'unavailable'" class="mt-2 text-[11px] leading-snug text-brown-dark">{{ adv.face.message }}</p>
                <p v-else class="mt-2 text-[11px] leading-snug text-muted">{{ USE_API ? 'Unggah foto untuk deteksi otomatis atau pilih bentuk wajah secara manual.' : 'Analisis otomatis tersedia saat terhubung ke backend. Pilih bentuk wajah yang paling mirip dengan Anda.' }}</p>
              </div>
            </div>
          </div>
        </section>

        <!-- Preferensi -->
        <section class="panel p-5 sm:p-8">
          <span class="inline-flex items-center gap-1.5 rounded bg-sand px-2 py-1 text-[10px] font-semibold uppercase tracking-wider"><AppIcon name="sliders" :size="12" />Preferensi personal</span>
          <h2 class="mt-3 text-3xl">Preferensi & Kebutuhan Gaya</h2>
          <p class="mt-1 text-sm text-muted">Tentukan aktivitas harian, siluet bingkai, warna favorit, serta anggaran Anda.</p>

          <fieldset class="mt-8">
            <legend class="flex w-full items-baseline justify-between"><span class="font-semibold">Kategori A: Penggunaan</span><span class="caps !text-[10px] !text-brown">Dapat pilih lebih dari satu</span></legend>
            <div class="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-5">
              <button v-for="u in USAGES" :key="u.value" type="button" :aria-pressed="state.usages.includes(u.value)" class="rounded-lg px-2 py-4 text-center transition-colors" :class="state.usages.includes(u.value) ? 'bg-ink text-white' : 'bg-sand hover:bg-stone'" @click="adv.toggleUsage(u.value)">
                <span class="mx-auto grid h-12 w-12 place-items-center rounded-xl" :class="state.usages.includes(u.value) ? 'bg-white/15' : 'bg-white'"><AppIcon :name="u.icon" :size="24" /></span>
                <span class="mt-2 block text-sm font-medium">{{ u.label }}</span><span class="mt-0.5 block text-[9px] font-semibold uppercase tracking-wider opacity-60">{{ u.sub }}</span>
              </button>
            </div>
          </fieldset>

          <fieldset class="mt-8">
            <legend class="flex w-full items-baseline justify-between"><span class="font-semibold">Kategori B: Gaya Frame</span><span class="caps !text-[10px] !text-brown">Pilih satu</span></legend>
            <div class="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-3">
              <button
                v-for="s in STYLES"
                :key="s.value"
                type="button"
                :aria-pressed="state.style === s.value"
                class="group relative aspect-[4/3] overflow-hidden rounded-xl border-2 bg-[#f8f7f2] text-left transition-all duration-200 focus-visible:outline-offset-4"
                :class="state.style === s.value ? 'border-ink shadow-lg' : 'border-line hover:border-ink/70 hover:shadow-lg'"
                @click="state.style = s.value"
              >
                <img :src="STYLE_IMAGES[s.value]" :alt="`Frame gaya ${s.label}`" class="absolute inset-0 h-full w-full object-contain transition-transform duration-300 group-hover:scale-[1.03]" loading="lazy" decoding="async" />
                <span class="absolute left-2.5 top-2.5 rounded-md bg-white/90 px-2.5 py-1.5 text-xs font-semibold text-ink shadow-sm sm:left-3 sm:top-3 sm:text-sm">{{ s.label }}</span>
                <span v-if="state.style === s.value" class="absolute right-2.5 top-2.5 grid h-7 w-7 place-items-center rounded-full bg-ink text-white shadow-sm sm:right-3 sm:top-3">
                  <AppIcon name="check" :size="14" />
                </span>
              </button>
            </div>
          </fieldset>

          <fieldset class="mt-8">
            <legend class="flex w-full items-baseline justify-between"><span class="font-semibold">Kategori C: Pilihan Warna</span><span class="caps !text-[10px] !text-brown">Pilih warna utama</span></legend>
            <div class="mt-3 grid grid-cols-3 gap-2 sm:grid-cols-6">
              <button v-for="c in COLORS" :key="c.value" type="button" :aria-pressed="state.color === c.value" class="rounded-lg bg-sand px-2 py-3 text-center text-xs transition-all hover:bg-stone" :class="{ 'ring-2 ring-ink': state.color === c.value }" @click="state.color = c.value">
                <span class="mx-auto grid h-10 w-10 place-items-center rounded-lg border border-black/5 text-white" :style="{ background: c.hex }"><AppIcon v-if="state.color === c.value" name="check" :size="16" :class="c.value === 'transparan' || c.value === 'perak' ? 'text-ink' : ''" /></span>
                <span class="mt-2 block leading-tight">{{ c.advisorLabel }}</span>
              </button>
            </div>
          </fieldset>

          <fieldset class="mt-8">
            <legend class="flex w-full items-baseline justify-between"><span class="font-semibold">Kategori D: Rentang Anggaran</span><span class="caps !text-[10px] !text-brown">Termasuk Lensa Biasa</span></legend>
            <div class="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-5">
              <button v-for="(b, i) in BUDGETS" :key="b.name" type="button" :aria-pressed="state.budget === i" class="rounded-lg p-4 text-left transition-colors" :class="state.budget === i ? 'bg-ink text-white' : 'bg-sand hover:bg-stone'" @click="state.budget = i">
                <span class="block text-[10px] font-semibold uppercase tracking-wider" :class="state.budget === i ? 'text-peach' : 'text-muted'">{{ b.name }}</span>
                <span class="mt-1 block font-display text-lg leading-tight">{{ b.label }}</span>
              </button>
            </div>
          </fieldset>
        </section>
      </div>

      <aside class="space-y-5 lg:sticky lg:top-24 lg:self-start">
        <section class="panel p-5">
          <div class="flex items-center justify-between"><p class="eyebrow !text-muted">Bobot penilaian</p><AppIcon name="scale" :size="16" /></div>
          <h2 class="mt-2 text-2xl">Ringkasan Bobot</h2>
          <ul class="mt-4 space-y-3">
            <li v-for="w in weights" :key="w.label"><div class="flex justify-between text-[10px] font-semibold uppercase tracking-wider"><span>{{ w.label }}</span><span>{{ w.value }}%</span></div><div class="mt-1 h-1.5 rounded-full bg-sand"><div class="h-full rounded-full" :class="w.color" :style="{ width: `${w.width}%` }" /></div></li>
          </ul>
        </section>
        <section class="panel p-5">
          <p class="eyebrow !text-muted">Ringkasan profil pilihan</p>
          <dl class="mt-4 space-y-3 text-sm">
            <div v-for="r in adv.profile.value" :key="r.k" class="flex justify-between gap-4"><dt class="caps !text-[10px]">{{ r.k }}:</dt><dd class="text-right font-medium">{{ r.v }}</dd></div>
          </dl>
          <p v-if="!adv.isPro.value && adv.freeUsage.value" class="mt-5 rounded-lg bg-sand px-3 py-2.5 text-xs" role="status">Free: <b>{{ adv.freeUsage.value.used }}/{{ adv.freeUsage.value.limit }} konsultasi</b> bulan ini · tersisa {{ adv.freeUsage.value.remaining }}</p>
          <p v-if="!adv.isPro.value && adv.freeUsage.value && adv.freeUsage.value.remaining === 0" class="mt-2 text-center text-xs text-brown-dark">Kuota habis. Anda bisa berkonsultasi lagi bulan depan.</p>
          <p v-else-if="!adv.isPro.value && adv.freeUsageLoading.value" class="mt-5 text-center text-xs text-muted" role="status">Memeriksa kuota konsultasi…</p>
          <p v-if="!adv.isPro.value && adv.freeUsageError.value" class="mt-2 text-center text-xs text-danger" role="alert">{{ adv.freeUsageError.value }}</p>
          <BaseButton block size="lg" class="mt-3" :disabled="!adv.complete.value || busy || (!adv.isPro.value && (adv.freeUsageLoading.value || !adv.freeUsage.value || adv.freeUsage.value.remaining === 0))" @click="submit">{{ busy ? 'Menghitung…' : !adv.isPro.value && (adv.freeUsageLoading.value || !adv.freeUsage.value) ? 'Memeriksa kuota…' : !adv.isPro.value && adv.freeUsage.value?.remaining === 0 ? 'Kuota bulan ini habis' : 'Hitung Rekomendasi Frame' }} <AppIcon v-if="!busy" name="arrow-right" :size="16" /></BaseButton>
          <p class="mt-2 text-center text-[10px] uppercase tracking-wider text-muted">{{ adv.complete.value ? 'Rekomendasi dihitung dari katalog aktif terbaru' : 'Lengkapi foto dan semua preferensi' }}</p>
          <p v-if="errorMsg" class="mt-3 text-center text-sm text-danger" role="alert">{{ errorMsg }}</p>
        </section>
      </aside>
    </div>
  </div>
</template>
