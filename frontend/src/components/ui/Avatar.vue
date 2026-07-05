<script setup lang="ts">
import { initials } from '@/utils/format';

withDefaults(defineProps<{ name?: string | null; size?: 'sm' | 'md' | 'lg' }>(), {
  size: 'md',
});

const sizes = { sm: 'h-8 w-8 text-xs', md: 'h-10 w-10 text-sm', lg: 'h-14 w-14 text-lg' };
</script>

<template>
  <span
    :class="[
      'inline-flex items-center justify-center rounded-full bg-primary/20 font-semibold text-primary',
      sizes[size],
    ]"
  >
    {{ initials(name) }}
  </span>
</template>
