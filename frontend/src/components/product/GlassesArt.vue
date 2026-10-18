<script setup lang="ts">
import type { FrameShape } from '@/types'

// Ilustrasi garis kacamata (pengganti foto bila file gambar belum ada / ikon gaya).
defineProps<{ shape: FrameShape; color?: string }>()
</script>

<template>
  <svg viewBox="0 0 200 90" fill="none" role="img" :aria-label="`Ilustrasi frame ${shape}`" class="h-auto w-full">
    <g :stroke="color ?? 'currentColor'" stroke-width="4" stroke-linejoin="round" stroke-linecap="round">
      <path d="M24 34 L4 29 M176 34 L196 29" />
      <path d="M87 40 Q100 30 113 40" />
      <g v-for="side in [0, 1]" :key="side" :transform="side ? 'translate(200 0) scale(-1 1)' : undefined" :fill="color ?? 'currentColor'" fill-opacity="0.08">
        <circle v-if="shape === 'round'" cx="55" cy="45" r="32" />
        <rect v-else-if="shape === 'square'" x="25" y="15" width="60" height="58" rx="9" />
        <rect v-else-if="shape === 'rectangle'" x="22" y="24" width="66" height="42" rx="7" />
        <path v-else-if="shape === 'cat-eye'" d="M24 30 Q50 12 86 24 L84 58 Q70 76 44 68 Q22 60 24 30Z" />
        <path v-else-if="shape === 'aviator'" d="M24 26 Q55 18 86 26 Q90 52 70 66 Q52 76 34 62 Q20 48 24 26Z" />
        <polygon v-else points="40,15 70,15 87,45 70,75 40,75 23,45" />
      </g>
    </g>
  </svg>
</template>
