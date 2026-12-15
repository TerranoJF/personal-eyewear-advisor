<script setup lang="ts">
import { computed, onMounted } from 'vue'
import AppIcon from '@/components/ui/AppIcon.vue'
import { useUserAuth } from '@/services/userAuth'

const auth = useUserAuth()
const isPro = computed(() => auth.user.value?.plan === 'pro')

onMounted(() => { void auth.restore() })

function openAccount() {
  window.dispatchEvent(new Event('pea:open-account'))
}
</script>

<template>
  <div class="container-page py-10 sm:py-16">
    <header class="mx-auto max-w-3xl text-center">
      <p class="eyebrow">Paket Personal Eyewear Advisor</p>
      <h1 class="mt-3 text-4xl sm:text-5xl">Pilih cara terbaik untuk menemukan frame Anda</h1>
      <p class="mx-auto mt-4 max-w-2xl text-sm leading-relaxed text-muted">Mulai dengan akses Free, lalu upgrade ke PRO jika Anda membutuhkan konsultasi tanpa batas dan fitur laporan lebih lengkap.</p>
    </header>

    <div class="mx-auto mt-10 grid max-w-5xl gap-5 lg:grid-cols-2">
      <section class="panel flex flex-col p-6 sm:p-8">
        <div class="flex items-start justify-between gap-3">
          <div><p class="eyebrow">Untuk mencoba</p><h2 class="mt-2 font-display text-3xl">Free</h2></div>
          <span class="rounded-full bg-sand px-3 py-1 text-xs font-semibold">Rp0</span>
        </div>
        <p class="mt-3 text-sm text-muted">Cocok untuk mencoba konsultasi personal dan menjelajahi katalog.</p>
        <ul class="mt-6 flex-1 space-y-3 text-sm">
          <li class="flex gap-2"><AppIcon name="check" :size="17" class="mt-0.5 shrink-0 text-sageink" />2 konsultasi berhasil per bulan</li>
          <li class="flex gap-2"><AppIcon name="check" :size="17" class="mt-0.5 shrink-0 text-sageink" />Bisa pilih bentuk wajah manual atau unggah foto</li>
          <li class="flex gap-2"><AppIcon name="check" :size="17" class="mt-0.5 shrink-0 text-sageink" />Rekomendasi frame dan rincian kecocokan</li>
          <li class="flex gap-2 text-muted"><AppIcon name="lock" :size="17" class="mt-0.5 shrink-0" />Penyesuaian kombinasi preferensi terkunci</li>
          <li class="flex gap-2 text-muted"><AppIcon name="lock" :size="17" class="mt-0.5 shrink-0" />Ekspor laporan PDF terkunci</li>
        </ul>
        <div class="mt-8 rounded-lg border border-line px-4 py-3 text-center text-sm font-semibold">Akses dasar tersedia gratis</div>
      </section>

      <section class="relative flex flex-col overflow-hidden rounded-2xl border-2 border-ink bg-white p-6 shadow-card sm:p-8">
        <span class="absolute right-0 top-0 rounded-bl-xl bg-ink px-4 py-2 text-[10px] font-semibold uppercase tracking-wider text-white">Akses lengkap</span>
        <div class="flex items-start justify-between gap-3 pr-24">
          <div><p class="eyebrow">Untuk eksplorasi lebih bebas</p><h2 class="mt-2 font-display text-3xl">PRO</h2></div>
        </div>
        <p class="mt-3"><strong class="font-display text-3xl">Rp25.000</strong><span class="text-sm text-muted"> / 30 hari</span></p>
        <p class="mt-2 text-sm text-muted">Semua yang ada di Free, ditambah:</p>
        <ul class="mt-6 flex-1 space-y-3 text-sm">
          <li class="flex gap-2"><AppIcon name="check" :size="17" class="mt-0.5 shrink-0 text-sageink" />Konsultasi tanpa batas</li>
          <li class="flex gap-2"><AppIcon name="check" :size="17" class="mt-0.5 shrink-0 text-sageink" />Coba kombinasi preferensi dan lihat rekomendasi baru</li>
          <li class="flex gap-2"><AppIcon name="check" :size="17" class="mt-0.5 shrink-0 text-sageink" />Cetak atau simpan laporan konsultasi sebagai PDF</li>
          <li class="flex gap-2"><AppIcon name="check" :size="17" class="mt-0.5 shrink-0 text-sageink" />Status PRO aktif selama 30 hari setelah pembayaran terverifikasi</li>
        </ul>
        <button class="mt-8 inline-flex w-full items-center justify-center gap-2 rounded-lg bg-ink px-5 py-3.5 text-sm font-semibold text-white hover:bg-ink/90" @click="openAccount">
          {{ isPro ? 'Buka status akun PRO' : 'Masuk / Upgrade ke PRO' }} <AppIcon name="arrow-right" :size="16" />
        </button>
        <p class="mt-3 text-center text-[11px] text-muted">Pembayaran saat ini menggunakan Midtrans Sandbox untuk pengujian.</p>
      </section>
    </div>

    <p class="mx-auto mt-8 max-w-3xl text-center text-xs leading-relaxed text-muted">Pembayaran Sandbox adalah simulasi pengujian, bukan transaksi produksi. Status PRO hanya aktif setelah backend memverifikasi pembayaran.</p>
  </div>
</template>
