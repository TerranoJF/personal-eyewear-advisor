<script setup lang="ts">
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'
import BaseButton from '@/components/ui/BaseButton.vue'
import BrandLogo from '@/components/ui/BrandLogo.vue'
import AppIcon from '@/components/ui/AppIcon.vue'
import { USE_API } from '@/services/api'
import { useUserAuth } from '@/services/userAuth'

const open = ref(false)
const hidden = ref(false)
const accountOpen = ref(false)
const googleButton = ref<HTMLDivElement | null>(null)
const auth = useUserAuth()
const { user, loading, error, isPro } = auth
const googleClientId = import.meta.env.VITE_GOOGLE_CLIENT_ID?.trim() ?? ''
let lastScrollY = 0
let googleScriptPromise: Promise<void> | null = null
let googleButtonLoading = false
let googleInitialized = false
let googleButtonRendered = false
const links = [
  { to: '/', label: 'Beranda', exact: true },
  { to: '/frames', label: 'Katalog Frame' },
]

function loadGoogleIdentity(): Promise<void> {
  if (window.google) return Promise.resolve()
  if (googleScriptPromise) return googleScriptPromise
  googleScriptPromise = new Promise((resolve, reject) => {
    const script = document.createElement('script')
    script.src = 'https://accounts.google.com/gsi/client'
    script.async = true
    script.defer = true
    script.onload = () => resolve()
    script.onerror = () => {
      googleScriptPromise = null
      reject(new Error('Layanan login Google tidak dapat dimuat.'))
    }
    document.head.appendChild(script)
  })
  return googleScriptPromise
}

async function renderGoogleButton() {
  if (!USE_API || !googleClientId || googleButtonRendered || googleButtonLoading) return
  googleButtonLoading = true
  try {
    await loadGoogleIdentity()
    await nextTick()
    const target = googleButton.value
    if (!target || !window.google) return
    if (!googleInitialized) {
      window.google.accounts.id.initialize({
        client_id: googleClientId,
        callback: (response) => {
          void auth.loginWithGoogle(response.credential).catch((e: unknown) => {
            error.value = e instanceof Error ? e.message : 'Login Google gagal.'
          })
        },
        auto_select: false,
      })
      googleInitialized = true
    }
    window.google.accounts.id.renderButton(target, {
      type: 'standard',
      theme: 'outline',
      size: 'large',
      text: 'continue_with',
      shape: 'rectangular',
      width: 280,
    })
    googleButtonRendered = true
  } catch (e) {
    error.value = e instanceof Error ? e.message : 'Login Google gagal dimuat.'
  } finally {
    googleButtonLoading = false
  }
}

function formatPremiumUntil(value: string | null): string {
  if (!value) return 'Aktif'
  return new Date(value).toLocaleDateString('id-ID', { day: 'numeric', month: 'long', year: 'numeric' })
}

function logoutUser() {
  auth.logout()
  googleButtonRendered = false
  accountOpen.value = false
}

watch(accountOpen, (isOpen) => {
  if (isOpen && !user.value) void renderGoogleButton()
})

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
  void auth.restore()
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

      <div class="relative">
        <button
          class="inline-flex h-10 items-center gap-2 rounded-lg border border-line px-3 text-sm hover:bg-ink/5"
          :aria-expanded="accountOpen"
          aria-label="Buka akun"
          @click="accountOpen = !accountOpen"
        >
          <img v-if="user?.picture" :src="user.picture" alt="" class="h-6 w-6 rounded-full" referrerpolicy="no-referrer" />
          <AppIcon v-else name="user" :size="17" />
          <span>{{ user ? user.name : 'Akun' }}</span>
          <span class="rounded px-1.5 py-0.5 text-[9px] font-bold uppercase" :class="isPro ? 'bg-sage text-sageink' : 'bg-sand text-muted'">{{ isPro ? 'PRO' : 'FREE' }}</span>
        </button>

        <section v-show="accountOpen" class="absolute right-0 top-full z-50 mt-2 w-[min(20rem,calc(100vw-2rem))] rounded-xl border border-line bg-white p-5 shadow-card" aria-label="Panel akun">
          <template v-if="user">
            <div class="flex items-start gap-3">
              <img v-if="user.picture" :src="user.picture" alt="" class="h-11 w-11 rounded-full" referrerpolicy="no-referrer" />
              <span v-else class="grid h-11 w-11 place-items-center rounded-full bg-sand"><AppIcon name="user" :size="20" /></span>
              <div class="min-w-0">
                <p class="truncate font-semibold">{{ user.name }}</p>
                <p class="truncate text-xs text-muted">{{ user.email }}</p>
              </div>
            </div>
            <div class="mt-4 rounded-lg bg-sand p-3">
              <p class="caps !text-[10px]">Status akun</p>
              <p class="mt-1 font-display text-2xl">{{ isPro ? 'PRO' : 'FREE' }}</p>
              <p v-if="isPro" class="text-xs text-muted">Aktif sampai {{ formatPremiumUntil(user.premium_until) }}</p>
              <p v-else class="text-xs text-muted">Akses Premium belum tersedia.</p>
            </div>
            <button v-if="!isPro" class="mt-3 w-full rounded-lg border border-line px-3 py-2.5 text-sm text-muted" disabled>Upgrade ke PRO · segera hadir</button>
            <button class="mt-3 w-full rounded-lg bg-ink px-3 py-2.5 text-sm font-medium text-white hover:bg-ink/90" @click="logoutUser">Logout</button>
          </template>
          <template v-else>
            <p class="font-display text-xl">Masuk atau buat akun</p>
            <p class="mt-1 text-xs leading-relaxed text-muted">Gunakan akun Google. Akun Free dibuat otomatis saat pertama kali masuk.</p>
            <div class="mt-4 rounded-lg bg-sand p-3">
              <p class="caps !text-[10px]">Status akun</p>
              <p class="mt-1 font-display text-2xl">FREE</p>
              <p class="text-xs text-muted">Masuk dengan Google untuk menyimpan akun Anda.</p>
            </div>
            <button class="mt-3 w-full rounded-lg border border-line px-3 py-2.5 text-sm text-muted" disabled>Upgrade ke PRO · segera hadir</button>
            <div ref="googleButton" class="mt-4 flex min-h-10 justify-center" />
            <p v-if="!USE_API" class="mt-3 text-xs text-brown-dark">Login Google membutuhkan backend aktif.</p>
            <p v-else-if="!googleClientId" class="mt-3 text-xs text-brown-dark">Login Google belum dikonfigurasi. Atur VITE_GOOGLE_CLIENT_ID di frontend.</p>
            <p v-if="error" class="mt-3 text-xs text-danger" role="alert">{{ error }}</p>
          </template>
          <p v-if="loading" class="mt-3 text-center text-xs text-muted" role="status">Memproses akun…</p>
        </section>
      </div>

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
