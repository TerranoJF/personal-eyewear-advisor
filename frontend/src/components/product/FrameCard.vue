<script setup lang="ts">
import { RouterLink } from 'vue-router'
import SmartImage from '@/components/ui/SmartImage.vue'
import AppIcon from '@/components/ui/AppIcon.vue'
import { FACE_SHAPES, colorHex, labelOf } from '@/data/categories'
import { mainImage, rupiah } from '@/data/format'
import type { Frame } from '@/types'

defineProps<{ frame: Frame; score?: number }>()
</script>

<template>
  <article class="panel flex flex-col p-3 transition-shadow hover:shadow-lg">
    <div class="relative aspect-[4/3.4] overflow-hidden rounded-xl bg-sand p-3">
      <div class="absolute inset-x-5 top-5 z-10 flex items-center justify-between gap-2">
        <span v-if="frame.stock > 0" class="rounded bg-ink px-2.5 py-1.5 text-[10px] font-semibold text-white">Tersedia</span>
        <span v-else class="rounded bg-stone px-2.5 py-1.5 text-[10px] font-semibold">Restock</span>
        <span v-if="score !== undefined" class="rounded bg-white/90 px-2 py-1 font-mono text-[10px] font-semibold">{{ score }}% cocok</span>
        <span v-else class="rounded bg-white/90 px-2 py-1 text-[10px] font-medium text-muted">{{ frame.faceShapes.slice(0, 2).map((s) => labelOf(FACE_SHAPES, s)).join(' · ') }}</span>
      </div>
      <div class="h-full pt-8"><SmartImage :src="mainImage(frame, true)" :alt="frame.name" :shape="frame.shape" :color="colorHex(frame.color)" class="rounded" /></div>
    </div>
    <div class="flex flex-1 flex-col px-2 pb-2 pt-4">
      <p class="eyebrow !text-[10px]">{{ frame.brand }}</p>
      <h3 class="mt-1 text-[22px] leading-tight">{{ frame.name }}</h3>
      <p class="mt-auto pt-5 font-display text-2xl leading-none">{{ rupiah(frame.price) }}</p>
      <RouterLink :to="`/frames/${frame.id}`" class="mt-4 inline-flex items-center justify-center gap-2 rounded-lg bg-ink px-4 py-3 text-[11px] font-semibold uppercase tracking-[0.1em] text-white hover:bg-ink/80">
        Lihat detail frame <AppIcon name="arrow-right" :size="14" />
      </RouterLink>
    </div>
  </article>
</template>
