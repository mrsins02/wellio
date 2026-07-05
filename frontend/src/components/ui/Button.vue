<script setup lang="ts">
import { computed } from 'vue';
import { Loader2 } from 'lucide-vue-next';

type Variant = 'primary' | 'secondary' | 'ghost' | 'danger' | 'success';
type Size = 'sm' | 'md' | 'lg' | 'icon';

const props = withDefaults(
  defineProps<{
    variant?: Variant;
    size?: Size;
    type?: 'button' | 'submit' | 'reset';
    disabled?: boolean;
    loading?: boolean;
    block?: boolean;
  }>(),
  { variant: 'primary', size: 'md', type: 'button', disabled: false, loading: false, block: false },
);

const variants: Record<Variant, string> = {
  primary: 'bg-primary hover:bg-primary-hover active:bg-primary-pressed text-white',
  secondary:
    'border border-border bg-transparent hover:bg-surface text-text-primary',
  ghost: 'bg-transparent hover:bg-surface text-text-secondary hover:text-text-primary',
  danger: 'bg-critical hover:opacity-90 text-white',
  success: 'bg-accent hover:opacity-90 text-white',
};

const sizes: Record<Size, string> = {
  sm: 'h-8 px-3 text-sm gap-1.5',
  md: 'h-10 px-4 text-sm gap-2',
  lg: 'h-12 px-6 text-base gap-2',
  icon: 'h-10 w-10 justify-center',
};

const classes = computed(() => [
  'inline-flex items-center justify-center rounded-md font-medium transition-colors',
  'disabled:opacity-50 disabled:pointer-events-none select-none',
  variants[props.variant],
  sizes[props.size],
  props.block ? 'w-full' : '',
]);
</script>

<template>
  <button :type="type" :disabled="disabled || loading" :class="classes">
    <Loader2 v-if="loading" class="h-4 w-4 animate-spin" />
    <slot v-else />
  </button>
</template>
