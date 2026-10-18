<script setup lang="ts">
import { ref } from 'vue'
import { useRouter, RouterLink } from 'vue-router'
import AppIcon from '@/components/ui/AppIcon.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import BrandLogo from '@/components/ui/BrandLogo.vue'
import { USE_API } from '@/services/api'
import { useAuth } from '@/services/auth'

const router = useRouter()
const { login, demo } = useAuth()
const email = ref('')
const password = ref('')
const show = ref(false)
const error = ref('')
const busy = ref(false)

async function submit() {
  error.value = ''
  if (!email.value || !password.value) { error.value = 'Isi identitas operator dan kata sandi.'; return }
  busy.value = true
  try { await login(email.value.trim(), password.value); router.push({ name: 'admin' }) }
  catch (e) { error.value = (e as Error).message }
  finally { busy.value = false }
}
function fillDemo() { email.value = demo.email; password.value = demo.password }
</script>

<template>
  <div class="grid min-h-screen place-items-center bg-canvas px-4 py-10">
    <form class="panel w-full max-w-[560px] p-6 sm:p-12" novalidate @submit.prevent="submit">
      <div class="text-center">
        <span class="mx-auto grid h-14 w-14 place-items-center rounded-xl bg-stone/70"><AppIcon name="glasses" :size="28" /></span>
        <div class="mt-4 flex items-center justify-center gap-2"><BrandLogo /><span class="rounded bg-stone/70 px-1.5 py-0.5 text-[10px] font-semibold tracking-wider text-brown">OPS</span></div>
        <p class="mt-2 text-xs tracking-wider text-muted">Portal Operator & Pengelola Katalog Toko Online</p>
      </div>

      <p class="mt-8 flex gap-3 rounded-lg bg-sand px-4 py-3 text-sm text-muted"><AppIcon name="lock" :size="18" class="mt-0.5 text-brown" /><span><b class="text-ink">Akses Terbatas:</b> Khusus pengelola internal. Pelanggan toko tidak memerlukan akun untuk berbelanja.</span></p>

      <div class="mt-8">
        <label for="email" class="label">Identitas operator</label>
        <div class="relative"><AppIcon name="at" :size="18" class="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-muted" /><input id="email" v-model="email" type="email" autocomplete="username" placeholder="admin@eyeframe.id" class="w-full rounded-lg bg-sand py-3.5 pl-12 pr-4 text-sm" /></div>
      </div>
      <div class="mt-5">
        <div class="flex items-center justify-between"><label for="pw" class="label !mb-1.5">Kata sandi</label><button type="button" class="mb-1.5 inline-flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-brown" @click="show = !show"><AppIcon :name="show ? 'eye-off' : 'eye'" :size="14" />{{ show ? 'Sembunyikan' : 'Tampilkan' }}</button></div>
        <div class="relative"><AppIcon name="key" :size="18" class="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-muted" /><input id="pw" v-model="password" :type="show ? 'text' : 'password'" autocomplete="current-password" class="w-full rounded-lg bg-sand py-3.5 pl-12 pr-4 text-sm" /></div>
      </div>

      <p v-if="error" class="mt-4 text-sm text-danger" role="alert">{{ error }}</p>
      <BaseButton type="submit" block size="lg" class="mt-6" :disabled="busy">{{ busy ? 'Memproses…' : 'Masuk ke Panel Admin' }} <AppIcon v-if="!busy" name="arrow-right" :size="16" /></BaseButton>

      <template v-if="!USE_API">
        <button type="button" class="mt-8 flex w-full items-center gap-3 rounded-lg bg-sand px-4 py-3 text-left text-xs text-muted" @click="fillDemo"><AppIcon name="info" :size="16" class="text-brown" /><span class="tracking-wider">Kredensial demo:</span><span class="ml-auto rounded bg-white px-2 py-1 font-mono text-[11px] font-semibold text-ink">{{ demo.email }} / {{ demo.password }}</span></button>
        <p class="mt-2 text-center text-[10px] text-muted">Mode statis: login palsu, tidak terhubung backend. Klik kotak di atas untuk mengisi otomatis.</p>
      </template>
      <!-- <p v-else class="mt-8 rounded-lg bg-sand px-4 py-3 text-center text-xs text-muted">Masuk dengan akun admin yang diatur di file <span class="font-mono">.env</span> backend (ADMIN_EMAIL dan ADMIN_PASSWORD).</p> -->

      <RouterLink to="/" class="mt-6 flex items-center justify-center gap-2 text-xs font-semibold uppercase tracking-wider text-brown"><AppIcon name="arrow-left" :size="14" />Kembali ke toko online</RouterLink>
      <p class="mt-5 flex items-center justify-center gap-1.5 text-[10px] font-semibold uppercase tracking-wider text-muted"><AppIcon name="shield" :size="12" />Internal security v2.4</p>
    </form>
  </div>
</template>