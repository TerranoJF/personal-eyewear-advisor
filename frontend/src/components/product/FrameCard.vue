<script setup lang="ts">
import { RouterLink } from 'vue-router'
import SmartImage from '@/components/ui/SmartImage.vue'
import AppIcon from '@/components/ui/AppIcon.vue'
import { FACE_SHAPES, colorHex, labelOf } from '@/data/categories'
import { frameImage, rupiah } from '@/data/format'
import type { Frame } from '@/types'

defineProps<{ frame: Frame; score?: number }>()
</script>

<template>
  <article class="panel flex flex-col p-3">
    <div class="relative aspect-[4/3.4] overflow-hidden rounded-lg bg-sand p-3">
      <div class="absolute inset-x-5 top-5 z-10 flex items-center justify-between gap-2">
        <span v-if="frame.stock > 0" class="inline-flex items-center gap-1.5 rounded bg-ink px-2 py-1 text-[10px] font-semibold uppercase tracking-wider text-white"><span class="h-1.5 w-1.5 rounded-full bg-sage" />Stok tersedia</span>
        <span v-else class="rounded bg-stone px-2 py-1 text-[10px] font-semibold uppercase tracking-wider">Restock</span>
        <span v-if="score !== undefined" class="rounded bg-white/90 px-2 py-1 font-mono text-[10px] font-semibold">{{ score }}% cocok</span>
        <span v-else class="rounded bg-white/80 px-2 py-1 text-[10px] font-medium uppercase tracking-wider text-muted">{{ frame.faceShapes.slice(0, 2).map((s) => labelOf(FACE_SHAPES, s)).join(' · ') }}</span>
      </div>
      <div class="h-full pt-8"><SmartImage :src="frameImage(frame.sku)" :alt="frame.name" :shape="frame.shape" :color="colorHex(frame.color)" class="rounded" /></div>
    </div>
    <div class="flex flex-1 flex-col px-2 pb-2 pt-4">
      <p class="eyebrow">{{ frame.brand }}</p>
      <h3 class="mt-1 text-[22px] leading-tight">{{ frame.name }}</h3>
      <p class="mt-1.5 min-h-[2.5rem] text-xs leading-relaxed text-muted">{{ frame.subtitle }}</p>
      <div class="mt-4 flex items-end justify-between">
        <span class="font-display text-[24px] leading-none">{{ rupiah(frame.price) }}</span>
        <span class="font-mono text-[10px] text-muted">{{ frame.lensMm }}-{{ frame.bridgeMm }}-{{ frame.templeMm }} mm</span>
      </div>
      <RouterLink :to="`/frames/${frame.id}`" class="mt-4 inline-flex items-center justify-center gap-2 rounded-lg bg-ink px-4 py-3 text-[11px] font-semibold uppercase tracking-[0.1em] text-white hover:bg-ink/80">
        Lihat detail frame <AppIcon name="arrow-right" :size="14" />
      </RouterLink>
    </div>
  </article>
</template>
