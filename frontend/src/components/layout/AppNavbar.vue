<script setup lang="ts">
import { ref } from 'vue'
import { RouterLink } from 'vue-router'
import BaseButton from '@/components/ui/BaseButton.vue'
import BrandLogo from '@/components/ui/BrandLogo.vue'
import AppIcon from '@/components/ui/AppIcon.vue'

const open = ref(false)
const links = [
  { to: '/', label: 'Beranda', exact: true },
  { to: '/advisor', label: 'Cari Frame Saya' },
  { to: '/frames', label: 'Katalog Frame' },
]
</script>

<template>
  <header class="sticky top-0 z-40 border-b border-line bg-canvas/95 backdrop-blur">
    <nav class="container-page flex h-16 items-center justify-between gap-4 lg:h-[72px]" aria-label="Navigasi utama">
      <RouterLink to="/" class="flex items-center gap-4" @click="open = false">
        <BrandLogo suffix="Advisory" />
        <span class="hidden h-5 w-px bg-stone lg:block" />
        <span class="hidden text-[11px] uppercase tracking-[0.14em] text-muted lg:block">Kurasi Proporsi Wajah</span>
      </RouterLink>

      <ul class="hidden items-center gap-9 md:flex">
        <li v-for="l in links" :key="l.to">
          <RouterLink :to="l.to" class="text-sm text-ink/70 hover:text-ink" exact-active-class="!text-ink font-medium" :active-class="l.exact ? '' : '!text-ink font-medium'">{{ l.label }}</RouterLink>
        </li>
      </ul>

      <BaseButton to="/advisor" class="hidden md:inline-flex">Temukan Frame Sesuai Wajah</BaseButton>

      <button class="grid h-10 w-10 place-items-center rounded-lg hover:bg-ink/5 md:hidden" :aria-expanded="open" aria-label="Buka menu" @click="open = !open">
        <AppIcon :name="open ? 'x' : 'menu'" :size="22" />
      </button>
    </nav>

    <div v-if="open" class="border-t border-line bg-canvas md:hidden">
      <ul class="container-page flex flex-col py-3">
        <li v-for="l in links" :key="l.to"><RouterLink :to="l.to" class="block py-3 text-base" @click="open = false">{{ l.label }}</RouterLink></li>
        <li class="pt-2"><BaseButton to="/advisor" block @click="open = false">Temukan Frame Sesuai Wajah</BaseButton></li>
      </ul>
    </div>
  </header>
</template>
