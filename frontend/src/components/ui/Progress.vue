<script setup lang="ts">
import { computed } from 'vue';

const props = withDefaults(
  defineProps<{ value: number; max?: number; variant?: 'primary' | 'accent' | 'warning' }>(),
  { max: 100, variant: 'primary' },
);

const pct = computed(() => Math.min(100, Math.max(0, (props.value / props.max) * 100)));
const color = computed(
  () =>
    ({ primary: 'bg-primary', accent: 'bg-accent', warning: 'bg-warning' })[props.variant],
);
</script>

<template>
  <div class="h-2 w-full overflow-hidden rounded-full bg-surface">
    <div
      class="h-full rounded-full transition-all duration-300"
      :class="color"
      :style="{ width: `${pct}%` }"
      role="progressbar"
      :aria-valuenow="value"
      :aria-valuemax="max"
    />
  </div>
</template>
