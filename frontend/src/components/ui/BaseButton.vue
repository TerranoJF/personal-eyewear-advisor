<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink } from 'vue-router'

const props = withDefaults(defineProps<{
  variant?: 'primary' | 'secondary' | 'peach' | 'outline' | 'ghost' | 'danger'
  size?: 'sm' | 'md' | 'lg'
  to?: string
  href?: string
  type?: 'button' | 'submit'
  disabled?: boolean
  block?: boolean
  caps?: boolean
}>(), { variant: 'primary', size: 'md', type: 'button' })

const tag = computed(() => (props.to ? RouterLink : props.href ? 'a' : 'button'))
const attrs = computed(() =>
  props.to ? { to: props.to } : props.href ? { href: props.href, target: '_blank', rel: 'noopener noreferrer' } : { type: props.type, disabled: props.disabled },
)
const cls = computed(() => [
  'inline-flex items-center justify-center gap-2 rounded-lg font-medium transition-colors disabled:cursor-not-allowed disabled:opacity-40',
  props.block && 'w-full',
  props.caps && 'uppercase tracking-[0.1em] font-semibold',
  { sm: 'px-3.5 py-2 text-xs', md: 'px-5 py-3 text-sm', lg: 'px-6 py-4 text-sm' }[props.size],
  {
    primary: 'bg-ink text-white hover:bg-ink/80',
    secondary: 'bg-sand text-ink hover:bg-stone',
    peach: 'bg-peach text-ink hover:brightness-95',
    outline: 'border border-ink/15 bg-white text-ink hover:border-ink/40',
    ghost: 'text-ink hover:bg-ink/5',
    danger: 'bg-danger text-white hover:opacity-90',
  }[props.variant],
])
</script>

<template>
  <component :is="tag" v-bind="attrs" :class="cls"><slot /></component>
</template>
