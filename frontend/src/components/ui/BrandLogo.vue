<script setup lang="ts">
defineProps<{ suffix?: string }>()
</script>

<template>
  <span class="inline-flex items-baseline gap-1.5 whitespace-nowrap">
    <span class="font-display text-[26px] font-medium leading-none tracking-tight">Eyeframe</span>
    <span v-if="suffix" class="text-[10px] font-semibold uppercase tracking-[0.12em] text-brown">{{ suffix }}</span>
  </span>
</template>
