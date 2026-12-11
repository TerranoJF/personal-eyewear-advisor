<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'
import AppIcon from '@/components/ui/AppIcon.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import { rupiah } from '@/data/format'
import { useFrames } from '@/stores/framesStore'

const { byStatus } = useFrames()
const PER = 10
const pending = computed(() => byStatus('pending'))
const page = ref(1)
const pages = computed(() => Math.max(1, Math.ceil(pending.value.length / PER)))
const rows = computed(() => pending.value.slice((page.value - 1) * PER, page.value * PER))
watch(pages, (count) => { if (page.value > count) page.value = count })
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
      <div class="flex items-center justify-between gap-3"><h2 class="text-2xl">Antrean validasi</h2><BaseButton to="/admin/incoming" variant="secondary" size="sm">Buka antrean</BaseButton></div>
      <ul v-if="pending.length" class="mt-4 divide-y divide-line">
        <li v-for="f in rows" :key="f.id" class="flex flex-wrap items-center justify-between gap-2 py-3 text-sm"><span><b>{{ f.name }}</b><span v-if="f.submittedBy" class="text-muted"> · {{ f.submittedBy }}</span></span><span class="font-mono text-xs">{{ rupiah(f.price) }}</span></li>
      </ul>
      <p v-else class="mt-4 text-sm text-muted">Tidak ada produk yang menunggu validasi.</p>
      <div v-if="pending.length" class="mt-3 flex flex-col gap-3 border-t border-line pt-4 text-sm sm:flex-row sm:items-center sm:justify-between">
        <p>Menampilkan <b>{{ rows.length }}</b> dari <b>{{ pending.length }}</b> frame</p>
        <div v-if="pages > 1" class="flex items-center gap-1 text-xs">
          <button class="rounded px-3 py-2 font-semibold uppercase tracking-wider disabled:text-muted/50" :disabled="page === 1" @click="page--">Sebelumnya</button>
          <button v-for="n in pages" :key="n" class="h-8 w-8 rounded font-semibold" :class="n === page ? 'bg-ink text-white' : 'hover:bg-sand'" :aria-current="n === page" @click="page = n">{{ n }}</button>
          <button class="rounded px-3 py-2 font-semibold uppercase tracking-wider disabled:text-muted/50" :disabled="page === pages" @click="page++">Selanjutnya</button>
        </div>
      </div>
    </section>
  </div>
</template>
