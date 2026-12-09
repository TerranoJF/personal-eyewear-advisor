<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import AppIcon from '@/components/ui/AppIcon.vue'
import BaseButton from '@/components/ui/BaseButton.vue'

// Kamera perangkat lewat getUserMedia (butuh HTTPS atau localhost). Hasilnya satu foto diam, bukan streaming ke server.
const emit = defineEmits<{ captured: [file: File]; close: []; fallback: [] }>()
const video = ref<HTMLVideoElement>()
const ready = ref(false)
const error = ref('')
let stream: MediaStream | null = null

function stop() { stream?.getTracks().forEach((t) => t.stop()); stream = null }

onMounted(async () => {
  if (!navigator.mediaDevices?.getUserMedia) { error.value = 'Peramban ini tidak mendukung akses kamera langsung (butuh HTTPS atau localhost).'; return }
  try {
    stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'user', width: { ideal: 1280 }, height: { ideal: 960 } }, audio: false })
    if (!video.value) { stop(); return }
    video.value.srcObject = stream
    await video.value.play()
    ready.value = true
  } catch (e) {
    const name = (e as DOMException).name
    error.value = name === 'NotAllowedError' ? 'Izin kamera ditolak. Izinkan akses kamera pada pengaturan peramban, lalu coba lagi.'
      : name === 'NotFoundError' ? 'Kamera tidak ditemukan pada perangkat ini.'
      : 'Kamera tidak dapat dibuka. Mungkin sedang dipakai aplikasi lain.'
  }
})
onBeforeUnmount(stop)

function capture() {
  const v = video.value
  if (!v || !v.videoWidth) return
  const canvas = document.createElement('canvas')
  canvas.width = v.videoWidth
  canvas.height = v.videoHeight
  canvas.getContext('2d')?.drawImage(v, 0, 0) // frame asli (tidak dicerminkan) agar analisis akurat
  canvas.toBlob((blob) => { if (blob) emit('captured', new File([blob], 'kamera.jpg', { type: 'image/jpeg' })) }, 'image/jpeg', 0.92)
}
</script>

<template>
  <div class="fixed inset-0 z-50 flex items-end justify-center bg-ink/60 sm:items-center sm:p-4" role="dialog" aria-modal="true" aria-label="Ambil foto dengan kamera" @keydown.esc="emit('close')">
    <div class="w-full max-w-lg rounded-t-2xl bg-white p-4 sm:rounded-2xl sm:p-6">
      <div class="flex items-center justify-between"><h2 class="text-2xl">Ambil foto wajah</h2><button class="grid h-9 w-9 place-items-center rounded-full hover:bg-sand" aria-label="Tutup" @click="emit('close')"><AppIcon name="x" :size="18" /></button></div>

      <div v-if="error" class="mt-4 rounded-lg bg-sand p-4 text-sm" role="alert">
        <p class="text-danger">{{ error }}</p>
        <BaseButton variant="outline" size="sm" class="mt-3" @click="emit('fallback')">Pilih atau ambil lewat berkas</BaseButton>
      </div>
      <template v-else>
        <div class="relative mt-4 aspect-[4/3] overflow-hidden rounded-xl bg-ink">
          <video ref="video" class="h-full w-full -scale-x-100 object-cover" playsinline muted />
          <div v-if="ready" class="pointer-events-none absolute inset-0 grid place-items-center"><span class="h-[78%] w-[48%] rounded-[50%] border-2 border-dashed border-white/70" /></div>
          <p v-if="!ready" class="absolute inset-0 grid place-items-center text-sm text-white/80">Membuka kamera…</p>
        </div>
        <p class="mt-3 text-xs text-muted">Hadap lurus ke kamera, wajah di dalam garis putus-putus, pencahayaan merata. Hanya satu orang dalam bingkai.</p>
        <div class="mt-4 flex justify-end gap-2"><BaseButton variant="ghost" @click="emit('close')">Batal</BaseButton><BaseButton :disabled="!ready" @click="capture"><AppIcon name="camera" :size="16" />Ambil foto</BaseButton></div>
      </template>
    </div>
  </div>
</template>
