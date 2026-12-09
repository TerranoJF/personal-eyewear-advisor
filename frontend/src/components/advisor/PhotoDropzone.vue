<script setup lang="ts">
import { ref } from 'vue'
import AppIcon from '@/components/ui/AppIcon.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import CameraCapture from './CameraCapture.vue'

// Validasi sisi-klien: format, ukuran, resolusi (FR-01 / NFR-05). Validasi final tetap di backend.
const emit = defineEmits<{ picked: [url: string, file: File] }>()
const MAX_MB = 5
const MIN_PX = 480
const TYPES = ['image/jpeg', 'image/png', 'image/webp']

const gallery = ref<HTMLInputElement>()
const camera = ref<HTMLInputElement>()
const error = ref('')
const busy = ref(false)
const dragging = ref(false)
const showCamera = ref(false)
function onCaptured(file: File) { showCamera.value = false; handle(file) } // foto kamera divalidasi sama seperti unggahan
function useFileFallback() { showCamera.value = false; camera.value?.click() }

function measure(url: string) {
  return new Promise<{ w: number; h: number }>((res, rej) => {
    const img = new Image()
    img.onload = () => res({ w: img.naturalWidth, h: img.naturalHeight })
    img.onerror = () => rej(new Error('File gambar tidak bisa dibaca. Coba foto lain.'))
    img.src = url
  })
}

async function handle(file?: File) {
  if (!file) return
  error.value = ''
  if (!TYPES.includes(file.type)) { error.value = 'Format tidak didukung. Gunakan JPG, PNG, atau WebP.'; return }
  if (file.size > MAX_MB * 1024 * 1024) { error.value = `Ukuran foto melebihi ${MAX_MB} MB. Pilih foto lain atau kompres dulu.`; return }
  busy.value = true
  const url = URL.createObjectURL(file)
  try {
    const { w, h } = await measure(url)
    if (Math.min(w, h) < MIN_PX) { URL.revokeObjectURL(url); error.value = `Resolusi terlalu kecil (${w}×${h}). Minimal ${MIN_PX}px pada sisi terpendek.`; return }
    emit('picked', url, file)
  } catch (e) {
    URL.revokeObjectURL(url)
    error.value = (e as Error).message
  } finally { busy.value = false }
}
function onInput(e: Event) { const i = e.target as HTMLInputElement; const f = i.files?.[0]; i.value = ''; handle(f) }
function onDrop(e: DragEvent) { dragging.value = false; handle(e.dataTransfer?.files?.[0]) }
</script>

<template>
  <div>
    <input ref="gallery" type="file" accept="image/jpeg,image/png,image/webp" class="hidden" @change="onInput" />
    <input ref="camera" type="file" accept="image/*" capture="user" class="hidden" @change="onInput" />

    <div
      class="flex min-h-[260px] cursor-pointer flex-col items-center justify-center rounded-xl border border-dashed px-5 py-8 text-center transition-colors"
      :class="dragging ? 'border-brown bg-peach/30' : 'border-stone bg-sand'"
      role="button" tabindex="0" aria-label="Pilih atau tarik foto wajah"
      @click="gallery?.click()" @keydown.enter="gallery?.click()"
      @dragover.prevent="dragging = true" @dragleave="dragging = false" @drop.prevent="onDrop"
    >
      <span class="grid h-12 w-12 place-items-center rounded-xl bg-white shadow-card"><AppIcon name="camera" :size="22" /></span>
      <p class="mt-4 font-display text-lg">{{ busy ? 'Memeriksa foto…' : 'Tarik & lepas foto wajah' }}</p>
      <p class="mt-1 text-xs text-muted">atau klik untuk memilih file (JPG, PNG, maks {{ MAX_MB }} MB)</p>
      <p class="eyebrow mt-4">Pencahayaan netral · posisi tegak</p>
    </div>
    <BaseButton variant="outline" size="sm" block class="mt-3" @click="showCamera = true"><AppIcon name="camera" :size="14" />Gunakan kamera perangkat</BaseButton>
    <p v-if="error" class="mt-3 text-sm text-danger" role="alert">{{ error }}</p>
    <CameraCapture v-if="showCamera" @captured="onCaptured" @close="showCamera = false" @fallback="useFileFallback" />
  </div>
</template>
