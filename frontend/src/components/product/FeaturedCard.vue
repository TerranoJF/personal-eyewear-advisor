<script setup lang="ts">
import { RouterLink } from 'vue-router'
import SmartImage from '@/components/ui/SmartImage.vue'
import AppIcon from '@/components/ui/AppIcon.vue'
import { colorHex } from '@/data/categories'
import { frameImage, rupiah } from '@/data/format'
import type { Frame } from '@/types'

defineProps<{ frame: Frame }>()
</script>

<template>
  <article class="panel flex flex-col p-3">
    <div class="relative aspect-[4/4.2] rounded-lg bg-sand p-3">
      <span v-if="frame.badge" class="absolute left-5 top-5 z-10 max-w-[75%] rounded bg-white/90 px-2 py-1 text-[10px] font-semibold uppercase tracking-wider">{{ frame.badge }}</span>
      <span class="absolute right-5 top-5 z-10 grid h-7 w-7 place-items-center rounded-full bg-white/90 text-ink/70"><AppIcon name="bookmark" :size="14" /></span>
      <div class="h-full pt-8"><SmartImage :src="frameImage(frame.sku)" :alt="frame.name" :shape="frame.shape" :color="colorHex(frame.color)" class="rounded" /></div>
    </div>
    <div class="flex flex-1 flex-col px-2 pb-2 pt-4">
      <div class="flex items-baseline justify-between gap-2 text-[10px] uppercase tracking-wider text-muted">
        <span class="font-semibold">{{ frame.material }} {{ frame.shapeLabel }}</span><span class="normal-case tracking-normal">{{ frame.colorName }}</span>
      </div>
      <h3 class="mt-1 text-[22px] leading-tight">{{ frame.name }}</h3>
      <p class="mt-1.5 line-clamp-2 text-xs leading-relaxed text-muted">{{ frame.description }}</p>
      <div class="mt-auto flex items-end justify-between gap-2 pt-4">
        <div><p class="font-display text-xl leading-none">{{ rupiah(frame.price) }}</p><p class="mt-1 font-mono text-[9px] uppercase text-muted">Termasuk lensa standar</p></div>
        <RouterLink :to="`/frames/${frame.id}`" class="rounded bg-ink px-3 py-2 text-[11px] font-medium text-white hover:bg-ink/80">Lihat Detail</RouterLink>
      </div>
    </div>
  </article>
</template>
