<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import AppIcon from '@/components/ui/AppIcon.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import SmartImage from '@/components/ui/SmartImage.vue'
import { IMAGE_SLOTS } from '@/data/format'
import { useFrames } from '@/stores/framesStore'
import type { ImageSlot } from '@/types'

// Satu produk maksimal 4 foto, satu per slot. Backend memvalidasi ulang semuanya (format, ukuran, resolusi).
const props = defineProps<{ frameId: number }>()
const { getById, uploadImage, removeImage } = useFrames()

const frame = computed(() => getById(props.frameId))
const imageOf = (slot: ImageSlot) => frame.value?.images?.find((i) => i.slot === slot)

const input = ref<HTMLInputElement>()
const busy = reactive<Record<string, boolean>>({})
const errors = reactive<Record<string, string>>({})
let target: ImageSlot | null = null

function pick(slot: ImageSlot) { target = slot; input.value?.click() }

async function onFile(e: Event) {
  const el = e.target as HTMLInputElement
  const file = el.files?.[0]
  el.value = ''
  const slot = target
  if (!file || !slot) return
  errors[slot] = ''
  // Pra-cek cepat di peramban agar user tidak menunggu upload besar yang pasti ditolak.
  if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) { errors[slot] = 'Format harus JPG, PNG, atau WebP.'; return }
  if (file.size > 5 * 1024 * 1024) { errors[slot] = 'Ukuran melebihi 5 MB.'; return }
  busy[slot] = true
  try { await uploadImage(props.frameId, slot, file) } catch (err) { errors[slot] = (err as Error).message } finally { busy[slot] = false }
}

async function remove(slot: ImageSlot) {
  errors[slot] = ''
  busy[slot] = true
  try { await removeImage(props.frameId, slot) } catch (err) { errors[slot] = (err as Error).message } finally { busy[slot] = false }
}
</script>

<template>
  <div>
    <input ref="input" type="file" accept="image/jpeg,image/png,image/webp" class="hidden" @change="onFile" />
    <div class="grid grid-cols-2 gap-3 sm:grid-cols-4">
      <div v-for="s in IMAGE_SLOTS" :key="s.slot" class="rounded-lg bg-sand p-2">
        <div class="flex items-center justify-between px-1 pb-1.5 text-[10px] font-semibold uppercase tracking-wider">
          <span>{{ s.label }}</span><span v-if="s.required" class="rounded bg-peach px-1.5 py-0.5 text-brown-dark">Wajib</span>
        </div>
        <div class="relative aspect-[4/3] overflow-hidden rounded bg-white">
          <SmartImage v-if="imageOf(s.slot)" :src="imageOf(s.slot)!.thumbUrl" :alt="s.label" />
          <div v-else class="grid h-full place-items-center px-2 text-center text-[11px] text-muted">Belum ada foto</div>
          <div v-if="busy[s.slot]" class="absolute inset-0 grid place-items-center bg-white/70 text-xs font-medium">Memproses…</div>
        </div>
        <div class="mt-2 flex gap-1">
          <BaseButton variant="outline" size="sm" class="flex-1 !px-2" :disabled="busy[s.slot]" @click="pick(s.slot)"><AppIcon name="camera" :size="13" />{{ imageOf(s.slot) ? 'Ganti' : 'Unggah' }}</BaseButton>
          <BaseButton v-if="imageOf(s.slot)" variant="ghost" size="sm" class="!px-2 !text-danger" :disabled="busy[s.slot]" aria-label="Hapus foto" @click="remove(s.slot)"><AppIcon name="trash" :size="14" /></BaseButton>
        </div>
        <p v-if="errors[s.slot]" class="mt-1.5 text-[11px] leading-snug text-danger" role="alert">{{ errors[s.slot] }}</p>
      </div>
    </div>
    <p class="mt-3 text-[11px] leading-relaxed text-muted">JPG, PNG, atau WebP · maksimal 5 MB per foto · resolusi minimal 1200×900 px (disarankan 1600×1200) · satu foto per slot, maksimal 4 foto per produk. Metadata EXIF dihapus otomatis.</p>
  </div>
</template>
