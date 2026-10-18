<script setup lang="ts">
import { ref, watch } from 'vue'
import GlassesArt from '@/components/product/GlassesArt.vue'
import type { FrameShape } from '@/types'

// Menampilkan foto dari /public/images. Jika file belum ada, tampil ilustrasi sementara.
const props = withDefaults(defineProps<{
  src?: string | null
  alt?: string
  shape?: FrameShape
  color?: string
  fit?: 'cover' | 'contain'
}>(), { alt: '', shape: 'round', color: '#8A8579', fit: 'cover' })

const failed = ref(false)
watch(() => props.src, () => (failed.value = false))
</script>

<template>
  <div class="relative h-full w-full overflow-hidden bg-stone">
    <img v-if="src && !failed" :src="src" :alt="alt" loading="lazy" class="h-full w-full" :class="fit === 'cover' ? 'object-cover' : 'object-contain'" @error="failed = true" />
    <div v-else class="grid h-full w-full place-items-center px-[12%]" role="img" :aria-label="alt">
      <GlassesArt :shape="shape" :color="color" class="w-full max-w-[260px] opacity-80" />
    </div>
  </div>
</template>
