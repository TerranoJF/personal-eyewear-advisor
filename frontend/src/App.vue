<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import AppNavbar from '@/components/layout/AppNavbar.vue'
import AppFooter from '@/components/layout/AppFooter.vue'

const route = useRoute()
const bare = computed(() => route.matched.some((r) => r.meta.bare))
</script>

<template>
  <div class="flex min-h-screen flex-col">
    <a href="#main" class="sr-only focus:not-sr-only focus:absolute focus:left-2 focus:top-2 focus:z-50 focus:rounded focus:bg-white focus:px-3 focus:py-2">Lewati ke konten</a>
    <AppNavbar v-if="!bare" />
    <main id="main" class="flex-1"><RouterView /></main>
    <AppFooter v-if="!bare" />
  </div>
</template>
