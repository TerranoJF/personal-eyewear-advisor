<script setup lang="ts">
defineProps<{ title: string; hint?: string }>()
</script>

<template>
  <div class="rounded-2xl border border-dashed border-stone bg-white px-6 py-14 text-center">
    <p class="font-display text-xl">{{ title }}</p>
    <p v-if="hint" class="mx-auto mt-1 max-w-sm text-sm text-muted">{{ hint }}</p>
    <div class="mt-5"><slot /></div>
  </div>
</template>
