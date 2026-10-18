<script setup lang="ts">
import BaseButton from './BaseButton.vue'

defineProps<{ message: string }>()
defineEmits<{ retry: [] }>()
</script>

<template>
  <div class="rounded-2xl border border-danger/20 bg-danger/5 px-6 py-10 text-center" role="alert">
    <p class="font-display text-xl">Data belum bisa dimuat</p>
    <p class="mx-auto mt-1 max-w-md text-sm text-muted">{{ message }}</p>
    <BaseButton variant="secondary" class="mt-5" @click="$emit('retry')">Coba lagi</BaseButton>
  </div>
</template>