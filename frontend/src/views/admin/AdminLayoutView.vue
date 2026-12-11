<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import { RouterLink, RouterView, useRoute, useRouter } from 'vue-router'
import AppIcon from '@/components/ui/AppIcon.vue'
import BrandLogo from '@/components/ui/BrandLogo.vue'
import ErrorState from '@/components/ui/ErrorState.vue'
import LoadingState from '@/components/ui/LoadingState.vue'
import { useAuth } from '@/services/auth'
import { useFrames } from '@/stores/framesStore'

const route = useRoute()
const router = useRouter()
const { logout } = useAuth()
const { frames, loading, error, byStatus, loadAdmin } = useFrames()
onMounted(loadAdmin) // panel admin memuat semua status produk
const open = ref(false)
const desktopSidebarOpen = ref(true)
watch(() => route.fullPath, () => (open.value = false))

const nav = [
  { to: '/admin', name: 'admin', label: 'Ringkasan', icon: 'layout' },
  { to: '/admin/products', name: 'admin-products', label: 'Kelola Produk Frame', icon: 'grid' },
  { to: '/admin/incoming', name: 'admin-incoming', label: 'Validasi Produk Masuk', icon: 'clipboard' },
]
function doLogout() { logout(); router.push({ name: 'admin-login' }) }
</script>

<template>
  <div class="min-h-screen bg-canvas lg:grid" :class="desktopSidebarOpen ? 'lg:grid-cols-[272px_minmax(0,1fr)]' : 'lg:grid-cols-[minmax(0,1fr)]'">
    <aside v-if="desktopSidebarOpen" class="hidden border-r border-line bg-sand/60 lg:block">
      <div class="sticky top-0 p-6">
        <BrandLogo /><p class="mt-1 text-[10px] font-semibold uppercase tracking-[0.14em] text-muted">Panel admin operator</p>
        <nav class="mt-10 space-y-1" aria-label="Menu admin">
          <RouterLink v-for="n in nav" :key="n.to" :to="n.to" class="flex items-center gap-3 rounded-lg px-4 py-3 text-sm hover:bg-stone/60" :class="route.name === n.name ? '!bg-ink text-white hover:!bg-ink' : ''"><AppIcon :name="n.icon" :size="18" />{{ n.label }}
            <span v-if="n.name === 'admin-incoming' && byStatus('pending').length" class="ml-auto rounded-full bg-peach px-2 py-0.5 text-[10px] font-semibold text-ink">{{ byStatus('pending').length }}</span></RouterLink>
        </nav>
        <button class="mt-16 flex w-full items-center gap-3 rounded-lg px-4 py-3 text-sm hover:bg-stone/60" @click="doLogout"><AppIcon name="logout" :size="18" />Keluar</button>
      </div>
    </aside>

    <div class="min-w-0">
      <header class="border-b border-line bg-canvas">
        <div class="flex h-16 items-center justify-between px-4 sm:px-8">
          <div class="flex items-center gap-3">
            <button class="grid h-10 w-10 place-items-center rounded-lg hover:bg-ink/5 lg:hidden" aria-label="Menu" :aria-expanded="open" @click="open = !open"><AppIcon :name="open ? 'x' : 'menu'" :size="22" /></button>
            <button class="hidden h-10 w-10 place-items-center rounded-lg hover:bg-ink/5 lg:grid" :aria-label="desktopSidebarOpen ? 'Tutup sidebar admin' : 'Buka sidebar admin'" :aria-expanded="desktopSidebarOpen" @click="desktopSidebarOpen = !desktopSidebarOpen"><AppIcon name="menu" :size="20" /></button>
            <p class="flex items-center gap-2 text-[11px] font-semibold uppercase tracking-wider"><span class="h-2 w-2 rounded-full bg-brown" />Panel Admin</p>
          </div>
          <div class="flex items-center gap-3"><span class="hidden text-sm text-muted sm:block">Admin Katalog</span><span class="grid h-10 w-10 place-items-center rounded-full bg-ink text-white"><AppIcon name="user" :size="18" /></span></div>
        </div>
        <nav v-if="open" class="border-t border-line bg-sand/60 px-4 py-3 lg:hidden" aria-label="Menu admin">
          <RouterLink v-for="n in nav" :key="n.to" :to="n.to" class="flex items-center gap-3 rounded-lg px-3 py-3 text-sm" :class="route.name === n.name ? 'bg-ink text-white' : ''"><AppIcon :name="n.icon" :size="18" />{{ n.label }}</RouterLink>
          <button class="flex w-full items-center gap-3 rounded-lg px-3 py-3 text-sm" @click="doLogout"><AppIcon name="logout" :size="18" />Keluar</button>
        </nav>
      </header>
      <div class="px-7 py-6 sm:px-8 sm:py-8">
        <ErrorState v-if="error" :message="error" @retry="loadAdmin" />
        <LoadingState v-else-if="loading && !frames.length" label="Memuat data katalog…" />
        <RouterView v-else />
      </div>
    </div>
  </div>
</template>