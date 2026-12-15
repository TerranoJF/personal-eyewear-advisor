<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import AppIcon from '@/components/ui/AppIcon.vue'

const props = defineProps<{ feature: 'preferences' | 'pdf' }>()
const emit = defineEmits<{ close: [] }>()
const content = computed(() => props.feature === 'preferences'
  ? {
      title: 'Coba kombinasi gaya lain',
      description: 'Ubah preferensi gaya, aktivitas, warna, atau anggaran untuk melihat rekomendasi tambahan tanpa memulai konsultasi dari awal.',
    }
  : {
      title: 'Simpan laporan sebagai PDF',
      description: 'Bawa pulang ringkasan profil, rekomendasi frame, rincian skor, spesifikasi, dan pilihan alternatif dalam laporan PDF.',
    })
</script>

<template>
  <div class="fixed inset-0 z-[70] grid place-items-center bg-ink/60 p-4" @click.self="emit('close')">
    <section class="w-full max-w-md rounded-2xl bg-white p-6 shadow-card sm:p-8" role="dialog" aria-modal="true" aria-labelledby="pro-feature-title">
      <div class="flex items-start justify-between gap-4">
        <span class="grid h-12 w-12 place-items-center rounded-xl bg-sand text-brown"><AppIcon name="gem" :size="22" /></span>
        <button class="grid h-9 w-9 place-items-center rounded-full text-muted hover:bg-sand hover:text-ink" aria-label="Tutup" @click="emit('close')"><AppIcon name="x" :size="18" /></button>
      </div>
      <p class="eyebrow mt-5">Fitur PRO</p>
      <h2 id="pro-feature-title" class="mt-2 font-display text-3xl">{{ content.title }}</h2>
      <p class="mt-3 text-sm leading-relaxed text-muted">{{ content.description }}</p>
      <p class="mt-5 rounded-lg bg-sand px-4 py-3 text-sm"><b>PRO:</b> konsultasi tanpa batas, penyesuaian preferensi, dan laporan PDF. Rp25.000 untuk 30 hari.</p>
      <div class="mt-6 grid gap-2 sm:grid-cols-2">
        <RouterLink to="/plans" class="inline-flex items-center justify-center gap-2 rounded-lg bg-ink px-4 py-3 text-center text-sm font-semibold text-white hover:bg-ink/90" @click="emit('close')">Bandingkan paket <AppIcon name="arrow-right" :size="15" /></RouterLink>
        <button class="rounded-lg border border-line px-4 py-3 text-sm font-semibold hover:bg-sand" @click="emit('close')">Nanti saja</button>
      </div>
    </section>
  </div>
</template>
