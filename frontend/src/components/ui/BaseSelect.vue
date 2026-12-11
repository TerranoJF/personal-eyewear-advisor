<script setup lang="ts" generic="T extends string">
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import AppIcon from '@/components/ui/AppIcon.vue'

interface SelectOption<Value extends string> {
  value: Value
  label: string
}

const props = withDefaults(defineProps<{
  id?: string
  modelValue: T
  options: SelectOption<T>[]
  label: string
  appearance?: 'field' | 'filter' | 'inline'
  fullWidth?: boolean
}>(), {
  appearance: 'filter',
  fullWidth: true,
})

const emit = defineEmits<{ 'update:modelValue': [value: T] }>()
const root = ref<HTMLElement | null>(null)
const trigger = ref<HTMLButtonElement | null>(null)
const optionButtons = ref<HTMLButtonElement[]>([])
const open = ref(false)
const selectedIndex = computed(() => props.options.findIndex((option) => option.value === props.modelValue))
const selectedLabel = computed(() => props.options[selectedIndex.value]?.label ?? '')

const triggerAppearance = computed(() => ({
  field: 'rounded-lg border border-line bg-white px-3 py-2.5 text-sm text-ink',
  filter: 'rounded-lg border border-line bg-sand px-4 py-3 text-sm text-ink hover:bg-stone',
  inline: 'rounded-md bg-transparent px-2 py-2 text-sm text-ink hover:bg-white/50',
}[props.appearance]))

function setOptionRef(element: unknown, index: number) {
  if (element instanceof HTMLButtonElement) optionButtons.value[index] = element
}

async function focusOption(index = selectedIndex.value) {
  await nextTick()
  optionButtons.value[index >= 0 ? index : 0]?.focus()
}

function openMenu(index = selectedIndex.value) {
  open.value = true
  void focusOption(index)
}

function closeMenu(returnFocus = false) {
  open.value = false
  if (returnFocus) void nextTick(() => trigger.value?.focus())
}

function toggleMenu() {
  if (open.value) closeMenu()
  else openMenu()
}

function choose(value: T) {
  emit('update:modelValue', value)
  closeMenu(true)
}

function handleTriggerKeydown(event: KeyboardEvent) {
  if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
    event.preventDefault()
    openMenu(event.key === 'ArrowUp' ? props.options.length - 1 : selectedIndex.value)
  } else if (event.key === 'Escape' && open.value) {
    event.preventDefault()
    closeMenu()
  }
}

function handleOptionKeydown(event: KeyboardEvent, index: number) {
  if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
    event.preventDefault()
    const direction = event.key === 'ArrowDown' ? 1 : -1
    const nextIndex = (index + direction + props.options.length) % props.options.length
    void focusOption(nextIndex)
  } else if (event.key === 'Home') {
    event.preventDefault()
    void focusOption(0)
  } else if (event.key === 'End') {
    event.preventDefault()
    void focusOption(props.options.length - 1)
  } else if (event.key === 'Escape') {
    event.preventDefault()
    closeMenu(true)
  }
}

function closeOnOutsideClick(event: PointerEvent) {
  if (!root.value?.contains(event.target as Node)) closeMenu()
}

function closeOnFocusLeave(event: FocusEvent) {
  const nextTarget = event.relatedTarget
  if (!(nextTarget instanceof Node) || !root.value?.contains(nextTarget)) closeMenu()
}

onMounted(() => document.addEventListener('pointerdown', closeOnOutsideClick))
onBeforeUnmount(() => document.removeEventListener('pointerdown', closeOnOutsideClick))
</script>

<template>
  <div ref="root" class="relative" :class="fullWidth ? 'w-full' : 'w-auto'" @focusout="closeOnFocusLeave">
    <button
      ref="trigger"
      :id="id"
      type="button"
      class="flex items-center justify-between gap-3 text-left transition-colors focus-visible:outline-offset-2"
      :class="[triggerAppearance, fullWidth ? 'w-full' : 'min-w-32']"
      :aria-label="`${label}: ${selectedLabel}`"
      aria-haspopup="listbox"
      :aria-expanded="open"
      @click="toggleMenu"
      @keydown="handleTriggerKeydown"
    >
      <span class="truncate">{{ selectedLabel }}</span>
      <AppIcon name="chevron-right" :size="15" class="transition-transform" :class="open ? '-rotate-90' : 'rotate-90'" />
    </button>
    <div
      v-if="open"
      role="listbox"
      :aria-label="label"
      class="absolute right-0 z-40 mt-2 max-h-64 min-w-48 overflow-y-auto rounded-xl border border-line bg-white p-1.5 shadow-card"
      :class="fullWidth ? 'left-0 w-full' : 'w-max'"
    >
      <button
        v-for="(option, index) in options"
        :key="option.value"
        :ref="(element) => setOptionRef(element, index)"
        type="button"
        role="option"
        :aria-selected="modelValue === option.value"
        class="flex w-full items-center justify-between gap-3 rounded-lg px-3 py-2.5 text-left text-sm transition-colors hover:bg-sand focus-visible:bg-sand"
        :class="modelValue === option.value ? 'bg-sand font-semibold text-ink' : 'text-muted'"
        @click="choose(option.value)"
        @keydown="handleOptionKeydown($event, index)"
      >
        {{ option.label }}<AppIcon v-if="modelValue === option.value" name="check" :size="15" />
      </button>
    </div>
  </div>
</template>
