<script setup lang="ts">
import { computed } from 'vue';

type Variant = 'normal' | 'success' | 'warning' | 'critical' | 'info' | 'inactive';

const props = withDefaults(defineProps<{ variant?: Variant }>(), { variant: 'normal' });

const map: Record<Variant, string> = {
  normal: 'bg-primary/15 text-primary',
  success: 'bg-accent/15 text-accent',
  warning: 'bg-warning/15 text-warning',
  critical: 'bg-critical/15 text-critical',
  info: 'bg-info/15 text-info',
  inactive: 'bg-text-disabled/15 text-text-muted',
};

const classes = computed(() => map[props.variant]);
</script>

<template>
  <span
    :class="[
      'inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium',
      classes,
    ]"
  >
    <slot />
  </span>
</template>
