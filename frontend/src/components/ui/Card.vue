<script setup lang="ts">
withDefaults(
  defineProps<{
    variant?: 'default' | 'elevated' | 'interactive';
    padded?: boolean;
  }>(),
  { variant: 'default', padded: true },
);
</script>

<template>
  <div
    :class="[
      'rounded-lg border border-border shadow-card',
      variant === 'elevated' ? 'bg-card-elevated' : 'bg-card',
      variant === 'interactive' ? 'transition-colors hover:border-primary/60 cursor-pointer' : '',
      padded ? 'p-5' : '',
    ]"
  >
    <slot />
  </div>
</template>
