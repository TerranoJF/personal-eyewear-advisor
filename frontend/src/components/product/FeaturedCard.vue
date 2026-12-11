<script setup lang="ts">
import { RouterLink } from 'vue-router'
import SmartImage from '@/components/ui/SmartImage.vue'
import { colorHex } from '@/data/categories'
import { mainImage, rupiah } from '@/data/format'
import type { Frame } from '@/types'

defineProps<{ frame: Frame }>()
</script>

<template>
  <article class="panel flex flex-col p-3 transition-shadow hover:shadow-lg">
    <div class="relative aspect-[4/3.5] overflow-hidden rounded-xl bg-sand p-3">
      <span v-if="frame.badge" class="absolute left-5 top-5 z-10 max-w-[75%] rounded bg-white/90 px-2 py-1 text-[10px] font-semibold uppercase tracking-wider">{{ frame.badge }}</span>
      <div class="h-full pt-8"><SmartImage :src="mainImage(frame, true)" :alt="frame.name" :shape="frame.shape" :color="colorHex(frame.color)" class="rounded" /></div>
    </div>
    <div class="flex flex-1 flex-col px-2 pb-2 pt-4">
      <p class="eyebrow !text-[10px]">{{ frame.brand }}</p>
      <h3 class="mt-1 text-[22px] leading-tight">{{ frame.name }}</h3>
      <div class="mt-auto flex items-center justify-between gap-2 pt-5">
        <span class="font-display text-2xl leading-none">{{ rupiah(frame.price) }}</span>
        <RouterLink :to="`/frames/${frame.id}`" class="rounded-lg bg-ink px-3.5 py-2.5 text-[11px] font-semibold uppercase tracking-wider text-white hover:bg-ink/80">Lihat detail</RouterLink>
      </div>
    </div>
  </article>
</template>
