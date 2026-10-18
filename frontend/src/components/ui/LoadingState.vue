<script setup lang="ts">
defineProps<{ label?: string }>()
</script>

<template>
  <div class="flex flex-col items-center gap-3 py-16 text-muted" role="status" aria-live="polite">
    <span class="h-9 w-9 animate-spin rounded-full border-4 border-stone border-t-brown" />
    <p class="text-sm">{{ label ?? 'Memuat…' }}</p>
  </div>
</template>
