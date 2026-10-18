<script setup lang="ts">
import EmptyState from '@/components/ui/EmptyState.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
</script>

<template>
  <div class="container-page py-20">
    <EmptyState title="Halaman tidak ditemukan" hint="Alamat yang kamu buka tidak ada atau sudah dipindahkan.">
      <BaseButton to="/">Kembali ke beranda</BaseButton>
    </EmptyState>
  </div>
</template>
