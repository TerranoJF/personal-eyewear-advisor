<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import AppIcon from '@/components/ui/AppIcon.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import { rupiah } from '@/data/format'
import { useFrames } from '@/stores/framesStore'

const { byStatus } = useFrames()
const pending = computed(() => byStatus('pending'))
const cards = computed(() => [
  { l: 'Produk aktif', v: byStatus('active').length, i: 'store', to: '/admin/products' },
  { l: 'Produk nonaktif', v: byStatus('inactive').length, i: 'eye-off', to: '/admin/products' },
  { l: 'Menunggu validasi', v: pending.value.length, i: 'clipboard', to: '/admin/incoming' },
  { l: 'Perlu revisi', v: byStatus('revision').length, i: 'alert', to: '/admin/incoming' },
])
</script>

<template>
  <div>
    <p class="eyebrow">Panel admin operator</p>
    <h1 class="mt-2 text-4xl sm:text-5xl">Ringkasan Katalog</h1>
    <div class="mt-8 grid grid-cols-2 gap-4 xl:grid-cols-4">
      <RouterLink v-for="c in cards" :key="c.l" :to="c.to" class="panel p-5 transition-shadow hover:shadow-lg"><div class="flex items-center justify-between"><p class="caps">{{ c.l }}</p><AppIcon :name="c.i" :size="18" /></div><p class="mt-3 font-display text-5xl">{{ c.v }}</p></RouterLink>
    </div>
    <section class="panel mt-8 p-5 sm:p-8">
      <div class="flex items-center justify-between gap-3"><h2 class="text-2xl">Antrean validasi terbaru</h2><BaseButton to="/admin/incoming" variant="secondary" size="sm">Buka antrean</BaseButton></div>
      <ul v-if="pending.length" class="mt-4 divide-y divide-line">
        <li v-for="f in pending" :key="f.id" class="flex flex-wrap items-center justify-between gap-2 py-3 text-sm"><span><b>{{ f.name }}</b> <span class="text-muted">· {{ f.submittedBy }} · {{ f.submittedAgo }}</span></span><span class="font-mono text-xs">{{ rupiah(f.price) }}</span></li>
      </ul>
      <p v-else class="mt-4 text-sm text-muted">Tidak ada produk yang menunggu validasi.</p>
    </section>
  </div>
</template>
