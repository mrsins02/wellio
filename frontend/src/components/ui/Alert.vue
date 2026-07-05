<script setup lang="ts">
import { computed } from 'vue';
import { Info, AlertTriangle, AlertOctagon, CheckCircle2 } from 'lucide-vue-next';

type Variant = 'info' | 'warning' | 'critical' | 'success';
const props = withDefaults(defineProps<{ variant?: Variant; title?: string }>(), {
  variant: 'info',
});

const config = computed(
  () =>
    ({
      info: { icon: Info, cls: 'border-info/40 bg-info/10 text-info' },
      warning: { icon: AlertTriangle, cls: 'border-warning/40 bg-warning/10 text-warning' },
      critical: { icon: AlertOctagon, cls: 'border-critical/40 bg-critical/10 text-critical' },
      success: { icon: CheckCircle2, cls: 'border-accent/40 bg-accent/10 text-accent' },
    })[props.variant],
);
</script>

<template>
  <div :class="['flex gap-3 rounded-md border p-4', config.cls]" role="alert">
    <component :is="config.icon" class="mt-0.5 h-5 w-5 shrink-0" />
    <div class="flex-1 text-sm">
      <p v-if="title" class="font-semibold">{{ title }}</p>
      <div class="text-text-secondary"><slot /></div>
    </div>
  </div>
</template>
