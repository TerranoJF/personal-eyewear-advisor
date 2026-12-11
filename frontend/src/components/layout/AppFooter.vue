<script setup lang="ts">
import { RouterLink } from 'vue-router'
import BrandLogo from '@/components/ui/BrandLogo.vue'
import AppIcon from '@/components/ui/AppIcon.vue'
import { USE_API } from '@/services/api'
</script>

<template>
  <footer class="border-t border-line">
    <div class="border-b border-line bg-canvas">
      <div class="container-page flex flex-col gap-2 py-3 text-xs text-muted sm:flex-row sm:items-center sm:justify-between">
        <p class="flex items-center gap-2"><span class="h-1.5 w-1.5 rounded-full bg-muted/60" />Eyeframe · Balikpapan</p>
        <RouterLink to="/admin/login" class="inline-flex items-center gap-2 hover:text-ink">Login Admin <AppIcon name="arrow-right" :size="13" /></RouterLink>
      </div>
    </div>

    <div class="bg-sand">
      <div class="container-page grid gap-10 py-12 md:grid-cols-[1.4fr_1fr_1fr]">
        <div class="max-w-md">
          <BrandLogo suffix="Advisory" />
          <p class="mt-4 text-sm leading-relaxed text-muted">Bantu temukan frame berdasarkan bentuk wajah dan preferensi gaya Anda.</p>
        </div>
        <div>
          <p class="text-xs font-bold uppercase tracking-[0.12em]">Navigasi Toko</p>
          <ul class="mt-4 space-y-2 text-sm text-muted">
            <li><RouterLink to="/frames" class="hover:text-ink">Katalog Frame</RouterLink></li>
            <li><RouterLink to="/advisor" class="hover:text-ink">Rekomendasi Frame</RouterLink></li>
          </ul>
        </div>
        <div>
          <p class="text-xs font-bold uppercase tracking-[0.12em]">Privasi Pengguna</p>
          <p class="mt-4 text-sm leading-relaxed text-muted">{{ USE_API ? 'Foto dikirim ke server untuk analisis bentuk wajah dan tidak disimpan.' : 'Foto diproses di peramban dan tidak dikirim ke server.' }}</p>
        </div>
      </div>
      <div class="container-page flex flex-col gap-2 border-t border-stone py-5 text-[11px] uppercase tracking-[0.1em] text-muted sm:flex-row sm:justify-between">
        <p>© 2026 eyeframe Indonesia.</p>
      </div>
    </div>
  </footer>
</template>
