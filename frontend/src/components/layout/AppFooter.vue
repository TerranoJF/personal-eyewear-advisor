<script setup lang="ts">
import { RouterLink } from 'vue-router'
import BrandLogo from '@/components/ui/BrandLogo.vue'
import AppIcon from '@/components/ui/AppIcon.vue'
</script>

<template>
  <footer class="mt-20">
    <div class="border-y border-line bg-sand/60">
      <div class="container-page flex flex-col gap-2 py-3 text-xs text-muted sm:flex-row sm:items-center sm:justify-between">
        <p class="flex items-center gap-2"><span class="h-1.5 w-1.5 rounded-full bg-muted/60" />Toko Online Kacamata eyeframe Indonesia · Balikpapan</p>
        <RouterLink to="/admin/login" class="inline-flex items-center gap-2 hover:text-ink">Akses Khusus Operator Toko <AppIcon name="arrow-right" :size="13" /> Login Admin</RouterLink>
      </div>
    </div>

    <div class="bg-sand">
      <div class="container-page grid gap-10 py-12 md:grid-cols-[1.4fr_1fr_1fr]">
        <div class="max-w-md">
          <BrandLogo suffix="Studio" />
          <p class="mt-4 text-sm leading-relaxed text-muted">Toko Online Kacamata eyeframe Indonesia. Kurasi presisi bentuk frame sesuai proporsi anatomi wajah secara daring tanpa interpretasi fisik.</p>
          <p class="mt-4 text-sm text-muted">Jl. Ahmad Yani, Kel. Gn. Sari Ilir, Balikpapan, Kalimantan Timur.</p>
        </div>
        <div>
          <p class="text-xs font-bold uppercase tracking-[0.12em]">Navigasi Toko</p>
          <ul class="mt-4 space-y-2 text-sm text-muted">
            <li><RouterLink to="/frames" class="hover:text-ink">Katalog Frame</RouterLink></li>
            <li><RouterLink to="/advisor" class="hover:text-ink">Rekomendasi Frame</RouterLink></li>
          </ul>
        </div>
        <div>
          <p class="text-xs font-bold uppercase tracking-[0.12em]">Kebijakan & Privasi</p>
          <p class="mt-4 text-sm text-muted">Syarat & Ketentuan</p>
          <p class="mt-2 text-sm leading-relaxed text-muted">Analisis mandiri: foto diproses sementara langsung di peramban Anda tanpa penyimpanan permanen.</p>
        </div>
      </div>
      <div class="container-page flex flex-col gap-2 border-t border-stone py-5 text-[11px] uppercase tracking-[0.1em] text-muted sm:flex-row sm:justify-between">
        <p>© 2026 eyeframe Indonesia. Toko online spesialisasi kurasi proporsi wajah. Seluruh hak cipta dilindungi.</p>
        <p>Standar Presisi · Balikpapan</p>
      </div>
    </div>
  </footer>
</template>
