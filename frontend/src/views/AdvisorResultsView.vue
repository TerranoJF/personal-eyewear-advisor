<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppIcon from '@/components/ui/AppIcon.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import GlassesArt from '@/components/product/GlassesArt.vue'
import SmartImage from '@/components/ui/SmartImage.vue'
import { useAdvisor } from '@/composables/useAdvisor'
import ProFeatureModal from '@/components/account/ProFeatureModal.vue'
import { BUDGETS, COLORS, FACE_SHAPES, STYLES, USAGES, colorHex, joinLabels, labelOf } from '@/data/categories'
import { mainImage, rupiah } from '@/data/format'
import { partDetails, recommend } from '@/services/recommend'
import { useUserAuth } from '@/services/userAuth'
import { useFrames } from '@/stores/framesStore'
import type { ColorKey, Preferences, Style, Usage } from '@/types'

const router = useRouter()
const adv = useAdvisor()
const userAuth = useUserAuth()
const isPro = computed(() => userAuth.user.value?.plan === 'pro')
const { frames } = useFrames()
const { results, prefs, sessionId } = adv
onMounted(() => { void userAuth.restore() })

const sel = ref(0)
const top = computed(() => results.value[sel.value])
const alts = computed(() => results.value.slice(1, 5))
const details = computed(() => (top.value && prefs.value ? partDetails(top.value, prefs.value) : []))
const printAlternatives = computed(() => results.value.filter((_, index) => index !== sel.value).slice(0, 3))
const reportColor = computed(() => prefs.value ? COLORS.find((color) => color.value === prefs.value!.color)?.advisorLabel ?? '' : '')
const reportDate = new Intl.DateTimeFormat('id-ID', { dateStyle: 'long' }).format(new Date())

// Eksplorasi skenario (UC-04): ubah preferensi tanpa unggah ulang foto
const draft = ref<Omit<Preferences, 'faceShape'>>({ usages: [...(prefs.value?.usages ?? [])], style: prefs.value?.style ?? 'minimalis', color: prefs.value?.color ?? 'emas', budget: prefs.value?.budget ?? 0 })
const exploreStyles = STYLES.filter((s) => ['minimalis', 'klasik', 'modern', 'vintage'].includes(s.value))
const exploreUsages = USAGES.filter((u) => ['kantor', 'harian', 'layar', 'olahraga'].includes(u.value))
function toggleUsage(u: Usage) { const a = draft.value.usages; const i = a.indexOf(u); i >= 0 ? a.splice(i, 1) : a.push(u) }
function resetDraft() { if (prefs.value) draft.value = { usages: [...prefs.value.usages], style: prefs.value.style, color: prefs.value.color, budget: prefs.value.budget } }
const applied = ref(false)
const lockedFeature = ref<'preferences' | 'pdf' | null>(null)
function apply() {
  if (!isPro.value || !prefs.value || !draft.value.usages.length) return
  prefs.value = { ...prefs.value, ...draft.value, usages: [...draft.value.usages] }
  results.value = recommend(frames.value, prefs.value)
  // void adv.syncSession(prefs.value)
  sel.value = 0; applied.value = true
  setTimeout(() => (applied.value = false), 2500)
  window.scrollTo({ top: 0, behavior: 'smooth' })
}
function compare(i: number) { sel.value = i + 1; window.scrollTo({ top: 0, behavior: 'smooth' }) }
const summary = computed(() => prefs.value ? `Berdasarkan wajah ${prefs.value.faceShape}, gaya ${labelOf(STYLES, prefs.value.style)}, kebutuhan ${joinLabels(USAGES, prefs.value.usages)}, serta warna ${COLORS.find((c) => c.value === prefs.value!.color)?.advisorLabel}.` : '')
const print = () => { if (isPro.value) window.print() }
</script>

<template>
  <div v-if="top && prefs" class="results-page">
    <article v-if="isPro" class="print-report" aria-label="Laporan rekomendasi kacamata">
      <header class="print-masthead">
        <div>
          <p class="print-brand">PERSONAL EYEWEAR ADVISOR</p>
          <p class="print-subtitle">Laporan konsultasi dan rekomendasi frame</p>
        </div>
        <div class="print-meta">
          <p>{{ reportDate }}</p>
          <p>Sesi {{ sessionId }}</p>
        </div>
      </header>

      <section class="print-profile">
        <div>
          <span class="print-label">Bentuk wajah</span>
          <strong>{{ labelOf(FACE_SHAPES, prefs.faceShape) }}</strong>
        </div>
        <div>
          <span class="print-label">Gaya</span>
          <strong>{{ labelOf(STYLES, prefs.style) }}</strong>
        </div>
        <div>
          <span class="print-label">Aktivitas</span>
          <strong>{{ joinLabels(USAGES, prefs.usages) }}</strong>
        </div>
        <div>
          <span class="print-label">Anggaran</span>
          <strong>{{ BUDGETS[prefs.budget]?.label }}</strong>
        </div>
        <div>
          <span class="print-label">Warna pilihan</span>
          <strong>{{ reportColor }}</strong>
        </div>
      </section>

      <section class="print-section">
        <p class="print-kicker">Rekomendasi pilihan</p>
        <div class="print-feature">
          <div class="print-image-wrap">
            <img v-if="mainImage(top.frame)" :src="mainImage(top.frame)" :alt="top.frame.name" class="print-frame-image" />
            <GlassesArt v-else :shape="top.frame.shape" :color="colorHex(top.frame.color)" class="print-frame-art" />
          </div>
          <div>
            <p class="print-label">{{ top.frame.brand }} · {{ top.frame.origin }}</p>
            <h1 class="print-frame-name">{{ top.frame.name }}</h1>
            <p class="print-material">{{ top.frame.material }} · {{ top.frame.shapeLabel }}</p>
            <p class="print-price">{{ rupiah(top.frame.price) }}</p>
            <p class="print-score">{{ top.score }}% kecocokan</p>
          </div>
        </div>
        <div class="print-specs">
          <p><span>Tipe bridge</span><strong>{{ top.frame.bridgeType }}</strong></p>
          <p><span>Lensa bawaan</span><strong>{{ top.frame.lensType }}</strong></p>
          <p><span>Berat frame</span><strong>{{ top.frame.weightG }} gram</strong></p>
        </div>
      </section>

      <section class="print-section">
        <h2 class="print-heading">Mengapa frame ini direkomendasikan</h2>
        <ul class="print-reasons">
          <li v-for="reason in top.reasons" :key="reason.label"><strong>{{ reason.label }}:</strong> {{ reason.text }}</li>
        </ul>
      </section>

      <section class="print-section">
        <h2 class="print-heading">Rincian penilaian</h2>
        <div class="print-score-grid">
          <article v-for="detail in details" :key="detail.key" class="print-score-card">
            <div class="print-score-card-head">
              <strong>{{ detail.title }}</strong>
              <span>{{ detail.points }} / {{ detail.weight }}</span>
            </div>
            <p>{{ detail.desc }}</p>
          </article>
        </div>
      </section>

      <section v-if="printAlternatives.length" class="print-section">
        <h2 class="print-heading">Alternatif lainnya</h2>
        <div class="print-alternatives">
          <article v-for="recommendation in printAlternatives" :key="recommendation.frame.id" class="print-alternative">
            <p class="print-label">{{ recommendation.frame.brand }} · {{ recommendation.score }}% cocok</p>
            <strong>{{ recommendation.frame.name }}</strong>
            <span>{{ rupiah(recommendation.frame.price) }}</span>
          </article>
        </div>
      </section>

      <footer class="print-footer">
        Rekomendasi ini merupakan panduan gaya berdasarkan preferensi yang dipilih, bukan pengganti konsultasi kesehatan mata.
      </footer>
    </article>

    <div class="border-b border-line bg-sand/70">
      <div class="container-page py-3">
        <div class="flex flex-wrap items-center gap-x-3 gap-y-2 text-[11px] font-semibold uppercase tracking-wider">
          <span class="inline-flex items-center gap-2"><AppIcon name="check" :size="12" />01 Foto wajah <span class="rounded bg-stone px-1.5 py-0.5 font-normal normal-case">selesai</span></span><span class="text-muted">/</span>
          <span class="inline-flex items-center gap-2"><AppIcon name="check" :size="12" />02 Preferensi <span class="rounded bg-stone px-1.5 py-0.5 font-normal normal-case">selesai</span></span><span class="text-muted">/</span>
          <span class="inline-flex items-center gap-2"><span class="grid h-5 w-5 place-items-center rounded-full bg-ink text-[10px] text-white">3</span>03 Hasil rekomendasi <span class="rounded bg-sage px-1.5 py-0.5 font-normal normal-case text-sageink">aktif</span></span>
          <span class="ml-auto rounded bg-white px-3 py-1.5 normal-case tracking-normal">Tingkat kecocokan: <b>{{ top.score }}% sesuai</b></span>
        </div>
        <div class="mt-2 flex flex-wrap items-center justify-between gap-2 rounded bg-stone/50 px-3 py-2 text-xs"><p class="flex items-center gap-2"><AppIcon name="sliders" :size="14" /><b>Ringkasan Analisis:</b> {{ summary }}</p><RouterLink to="/advisor" class="inline-flex items-center gap-1.5 font-semibold uppercase tracking-wider text-brown">Ubah preferensi <AppIcon name="sliders" :size="13" /></RouterLink></div>
      </div>
    </div>

    <div class="container-page py-10">
      <!-- Rekomendasi utama -->
      <article class="panel overflow-hidden p-5 sm:p-10">
        <div class="flex flex-wrap items-center justify-between gap-2"><p class="eyebrow !text-ink/70">{{ sel === 0 ? 'Rekomendasi utama' : `Peringkat #${sel + 1}` }} <span class="text-muted">· Sesi {{ sessionId }}</span></p><span class="inline-flex items-center gap-1.5 rounded bg-sand px-3 py-1.5 text-[10px] font-semibold uppercase tracking-wider"><AppIcon name="star" :size="12" />Pilihan terbaik #{{ sel + 1 }}</span></div>
        <div class="mt-6 grid gap-8 lg:grid-cols-[1.15fr_1fr]">
          <div>
            <div class="relative aspect-[4/3] overflow-hidden rounded-lg bg-sand">
              <SmartImage :src="mainImage(top.frame)" :alt="top.frame.name" :shape="top.frame.shape" :color="colorHex(top.frame.color)" />
              <span class="absolute left-4 top-4 rounded bg-white px-3 py-2 font-display text-3xl shadow-card">{{ top.score }}<span class="ml-1 text-xs text-muted">/ 100</span></span>
            </div>
            <dl class="mt-3 grid grid-cols-3 gap-2 text-center">
              <div class="rounded bg-sand px-2 py-3"><dt class="caps !text-[9px]">Tipe bridge</dt><dd class="mt-1 text-sm font-medium">{{ top.frame.bridgeType }}</dd></div>
              <div class="rounded bg-sand px-2 py-3"><dt class="caps !text-[9px]">Lensa bawaan</dt><dd class="mt-1 text-sm font-medium">{{ top.frame.lensType }}</dd></div>
              <div class="rounded bg-sand px-2 py-3"><dt class="caps !text-[9px]">Berat frame</dt><dd class="mt-1 text-sm font-medium">{{ top.frame.weightG }} gram</dd></div>
            </dl>
          </div>
          <div class="flex flex-col">
            <p class="eyebrow !text-brown">Rekomendasi #{{ sel + 1 }}</p>
            <h1 class="mt-2 text-4xl leading-[1.1] sm:text-5xl">{{ top.frame.name }}</h1>
            <p class="caps mt-3 !text-ink/70">{{ top.frame.brand }} · {{ top.frame.origin }} | {{ top.frame.material }}</p>
            <p class="mt-4 font-display text-3xl">{{ rupiah(top.frame.price) }} <span class="font-sans text-xs text-muted">(termasuk {{ top.frame.lensType.toLowerCase() }})</span></p>
            <p class="caps mt-6 !text-ink">Alasan kecocokan:</p>
            <ul class="mt-2 space-y-2">
              <li v-for="r in top.reasons" :key="r.label" class="flex items-start gap-3 rounded-lg bg-sand px-4 py-3 text-sm"><AppIcon :name="r.icon" :size="18" class="mt-0.5" /><span><b>{{ r.label }}:</b> {{ r.text }}</span></li>
            </ul>
            <div class="mt-6"><BaseButton :to="`/frames/${top.frame.id}`" size="lg"><AppIcon name="eye" :size="16" />Lihat Detail Spesifikasi</BaseButton></div>
          </div>
        </div>
      </article>

      <!-- Rincian -->
      <section class="mt-10 rounded-2xl bg-sand p-5 sm:p-10">
        <div class="flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
          <div><p class="eyebrow">Laporan kesesuaian</p><h2 class="mt-2 text-3xl sm:text-4xl">Rincian Penilaian Rekomendasi</h2><p class="mt-2 text-sm text-muted">Penilaian objektif berdasarkan 5 parameter bentuk wajah dan gaya pribadi Anda.</p></div>
          <div class="flex items-center gap-4 rounded-xl bg-white px-5 py-3"><div><p class="caps !text-[9px]">Total kecocokan</p><p class="font-display text-2xl">{{ top.score }}% Cocok</p></div><span class="grid h-11 w-11 place-items-center rounded-lg bg-sand"><AppIcon name="check-circle" :size="22" /></span></div>
        </div>
        <div class="mt-6 grid gap-4 md:grid-cols-6">
          <div v-for="(d, i) in details" :key="d.key" class="panel p-5" :class="i < 3 ? 'md:col-span-2' : i === 3 ? 'md:col-span-2' : 'md:col-span-4'">
            <div class="flex items-start justify-between"><p class="font-mono text-[10px] uppercase tracking-wider text-muted">Bobot {{ d.weight }}% · Parameter {{ d.n }}</p><p class="font-display text-xl">{{ d.points }}<span class="font-mono text-xs text-muted"> / {{ d.weight }}.0</span></p></div>
            <h3 class="mt-1 text-xl font-semibold">{{ d.title }}</h3>
            <p class="mt-1 text-xs leading-relaxed text-muted">{{ d.desc }}</p>
            <div class="mt-3 h-1.5 rounded-full bg-sand"><div class="h-full rounded-full" :class="d.key === 'budget' ? 'bg-brown' : 'bg-ink'" :style="{ width: d.ratio * 100 + '%' }" /></div>
          </div>
        </div>
      </section>

      <!-- Alternatif -->
      <section class="mt-12">
        <p class="eyebrow">Pilihan lain</p>
        <div class="mt-2 flex flex-col gap-1 sm:flex-row sm:items-end sm:justify-between"><h2 class="text-3xl sm:text-4xl">Rekomendasi Alternatif Lainnya</h2><p class="caps !text-ink">Menampilkan {{ alts.length }} pilihan</p></div>
        <p class="mt-2 text-sm text-muted">{{ alts.length }} pilihan frame alternatif dengan skor tertinggi berikutnya.</p>
        <div class="mt-6 grid grid-cols-1 gap-5 min-[560px]:grid-cols-2 lg:grid-cols-4">
          <article v-for="(r, i) in alts" :key="r.frame.id" class="panel flex flex-col p-4" :class="{ 'ring-2 ring-ink': sel === i + 1 }">
            <div class="flex items-center justify-between font-mono text-[10px] font-semibold uppercase"><span>Peringkat #{{ i + 2 }}</span><span class="rounded bg-sand px-2 py-1">{{ r.score }}% Cocok</span></div>
            <div class="mt-3 aspect-square overflow-hidden rounded-lg"><SmartImage :src="mainImage(r.frame, true)" :alt="r.frame.name" :shape="r.frame.shape" :color="colorHex(r.frame.color)" /></div>
            <p class="mt-4 text-[10px] font-semibold uppercase tracking-wider text-muted">{{ r.frame.brand }}</p>
            <h3 class="text-2xl leading-tight">{{ r.frame.name }}</h3>
            <div class="mt-auto flex items-center justify-between pt-4"><span class="text-xs text-muted">{{ r.frame.shapeLabel }}</span><span class="font-display text-lg text-ink">{{ rupiah(r.frame.price) }}</span></div>
            <button class="mt-3 inline-flex items-center justify-center gap-2 rounded bg-sand py-2.5 text-xs font-medium hover:bg-stone" @click="compare(i)">Bandingkan <AppIcon name="arrow-right" :size="13" /></button>
          </article>
        </div>
      </section>

      <!-- Eksplorasi skenario -->
      <section v-if="isPro" class="mt-12 rounded-2xl bg-sand p-5 sm:p-10">
        <div class="flex items-start justify-between gap-3"><div><p class="eyebrow">Penyesuaian preferensi</p><h2 class="mt-2 text-3xl">Coba Kombinasi Gaya Lain</h2><p class="mt-1 text-sm text-muted">Ubah pilihan gaya atau anggaran untuk melihat alternatif kacamata secara langsung.</p></div></div>
        <div class="mt-6 grid gap-5 md:grid-cols-2 lg:grid-cols-4">
          <div><p class="caps !text-ink">Pilihan gaya</p><div class="mt-2 grid grid-cols-2 gap-1.5"><button v-for="s in exploreStyles" :key="s.value" class="rounded bg-white px-3 py-2.5 text-xs" :class="draft.style === s.value ? '!bg-ink text-white' : 'hover:bg-sand'" @click="draft.style = s.value as Style">{{ s.label }}</button></div></div>
          <div><p class="caps !text-ink">Rentang anggaran</p><div class="mt-2 grid grid-cols-2 gap-1.5"><button v-for="(b, i) in BUDGETS" :key="b.name" class="rounded bg-white px-3 py-2.5 text-xs" :class="draft.budget === i ? '!bg-ink text-white' : 'hover:bg-sand'" @click="draft.budget = i">{{ b.short }}</button></div></div>
          <div><p class="caps !text-ink">Penggunaan utama</p><div class="mt-2 grid grid-cols-2 gap-1.5"><button v-for="u in exploreUsages" :key="u.value" class="rounded bg-white px-3 py-2.5 text-xs" :class="draft.usages.includes(u.value) ? '!bg-ink text-white' : 'hover:bg-sand'" @click="toggleUsage(u.value)">{{ u.label === 'Membaca' ? 'Depan Layar' : u.label }}</button></div></div>
          <div><p class="caps !text-ink">Pilihan warna</p><div class="mt-2 grid grid-cols-2 gap-1.5"><button v-for="c in COLORS.slice(0, 6)" :key="c.value" class="flex items-center justify-between rounded bg-white px-3 py-2.5 text-xs" :class="draft.color === c.value ? '!bg-ink text-white' : 'hover:bg-sand'" @click="draft.color = c.value">{{ c.label }}<span class="h-2.5 w-2.5 rounded-full border border-white/40" :style="{ background: c.hex }" /></button></div></div>
        </div>
        <div class="mt-6 flex flex-wrap items-center justify-between gap-3 text-xs text-muted"><p class="flex items-center gap-2"><AppIcon name="refresh" :size="14" />Hasil langsung diperbarui tanpa perlu mengunggah ulang foto wajah.</p><div class="flex items-center gap-3"><button class="hover:text-ink" @click="resetDraft">Reset</button><BaseButton :disabled="!draft.usages.length" @click="apply"><AppIcon name="refresh" :size="15" />Terapkan Perubahan</BaseButton></div></div>
        <p v-if="applied" class="mt-3 text-sm text-sageink" role="status">Hasil diperbarui sesuai preferensi baru.</p>
      </section>
      <section v-else class="mt-12 flex flex-col gap-5 rounded-2xl border border-line bg-sand p-6 sm:flex-row sm:items-center sm:justify-between sm:p-10">
        <div class="flex items-start gap-4">
          <span class="grid h-12 w-12 shrink-0 place-items-center rounded-xl bg-white"><AppIcon name="lock" :size="22" /></span>
          <div>
            <p class="eyebrow">Fitur PRO</p>
            <h2 class="mt-2 text-3xl">Penyesuaian Preferensi</h2>
            <p class="mt-2 max-w-xl text-sm text-muted">Coba kombinasi gaya dan dapatkan rekomendasi tambahan. Fitur ini terkunci untuk akun Free.</p>
          </div>
        </div>
        <button class="inline-flex shrink-0 items-center justify-center gap-2 rounded-lg bg-ink px-5 py-3 text-xs font-semibold uppercase tracking-wider text-white hover:bg-ink/90" @click="lockedFeature = 'preferences'"><AppIcon name="lock" :size="14" />Lihat manfaat PRO</button>
      </section>

      <section v-if="isPro" class="no-print panel mt-10 flex flex-col gap-4 p-6 sm:flex-row sm:items-center sm:justify-between sm:p-10">
        <div><p class="eyebrow">Simpan hasil konsultasi</p><h2 class="mt-2 text-2xl sm:text-3xl">Simpan atau Teruskan Hasil Rekomendasi Anda</h2><p class="mt-1 max-w-xl text-sm text-muted">Cetak atau simpan hasil rekomendasi lengkap sebagai PDF melalui dialog cetak peramban.</p></div>
        <button class="inline-flex items-center justify-center gap-2 rounded-lg bg-brown px-6 py-4 text-sm font-medium text-white hover:bg-brown-dark" @click="print"><AppIcon name="printer" :size="16" />Cetak / Simpan PDF</button>
      </section>
      <section v-else class="no-print mt-10 flex flex-col gap-5 rounded-2xl border border-line bg-sand p-6 sm:flex-row sm:items-center sm:justify-between sm:p-10">
        <div class="flex items-start gap-4">
          <span class="grid h-12 w-12 shrink-0 place-items-center rounded-xl bg-white"><AppIcon name="lock" :size="22" /></span>
          <div>
            <p class="eyebrow">Fitur PRO</p>
            <h2 class="mt-2 text-2xl sm:text-3xl">Laporan PDF Konsultasi</h2>
            <p class="mt-2 max-w-xl text-sm text-muted">Simpan laporan rekomendasi, rincian skor, spesifikasi, dan alternatif sebagai PDF. Fitur ini tersedia untuk akun PRO.</p>
          </div>
        </div>
        <button class="inline-flex shrink-0 items-center justify-center gap-2 rounded-lg bg-ink px-5 py-3 text-xs font-semibold uppercase tracking-wider text-white hover:bg-ink/90" @click="lockedFeature = 'pdf'"><AppIcon name="lock" :size="14" />Lihat manfaat PRO</button>
      </section>
    </div>
    <ProFeatureModal v-if="lockedFeature" :feature="lockedFeature" @close="lockedFeature = null" />
  </div>
  <div v-else class="container-page py-20"><BaseButton @click="router.push({ name: 'advisor' })">Mulai konsultasi</BaseButton></div>
</template>
