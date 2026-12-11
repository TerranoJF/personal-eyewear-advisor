<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import BaseButton from '@/components/ui/BaseButton.vue'
import BrandLogo from '@/components/ui/BrandLogo.vue'
import AppIcon from '@/components/ui/AppIcon.vue'

const open = ref(false)
const hidden = ref(false)
let lastScrollY = 0
const links = [
  { to: '/', label: 'Beranda', exact: true },
  { to: '/frames', label: 'Katalog Frame' },
]

function showNavbar() {
  hidden.value = false
}

function handleScroll() {
  const currentY = window.scrollY
  const delta = currentY - lastScrollY

  if (currentY <= 8 || delta < -3) showNavbar()
  else if (delta > 3 && currentY > 80) hidden.value = true

  lastScrollY = currentY
}

function handlePointerMove(event: PointerEvent) {
  if (event.pointerType === 'mouse' && event.clientY <= 12) showNavbar()
}

onMounted(() => {
  lastScrollY = window.scrollY
  window.addEventListener('scroll', handleScroll, { passive: true })
  window.addEventListener('pointermove', handlePointerMove, { passive: true })
})

onBeforeUnmount(() => {
  window.removeEventListener('scroll', handleScroll)
  window.removeEventListener('pointermove', handlePointerMove)
})
</script>

<template>
  <header
    class="sticky top-0 z-40 border-b border-line bg-white/95 shadow-sm backdrop-blur transition-transform duration-300 ease-in-out"
    :class="hidden ? '-translate-y-full' : 'translate-y-0'"
    @focusin="showNavbar"
  >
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
