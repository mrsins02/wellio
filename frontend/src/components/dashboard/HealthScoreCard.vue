<script setup lang="ts">
import { computed } from 'vue';
import { useI18n } from 'vue-i18n';
import Card from '@/components/ui/Card.vue';

const props = defineProps<{ score: number | null }>();
const { t } = useI18n();

const value = computed(() => props.score ?? 0);
const ring = computed(() => {
  const c = 2 * Math.PI * 52;
  return { dash: c, offset: c - (value.value / 100) * c };
});
const color = computed(() => {
  if (value.value >= 75) return 'var(--color-accent)';
  if (value.value >= 50) return 'var(--color-warning)';
  return 'var(--color-critical)';
});
const label = computed(() => {
  if (props.score === null) return t('common.unknown');
  if (value.value >= 75) return 'Excellent';
  if (value.value >= 50) return 'Fair';
  return 'Needs attention';
});
</script>

<template>
  <Card>
    <p class="text-sm font-medium text-text-muted">{{ t('dashboard.healthScore') }}</p>
    <div class="mt-3 flex items-center gap-5">
      <div class="relative h-32 w-32 shrink-0">
        <svg viewBox="0 0 120 120" class="h-full w-full -rotate-90">
          <circle cx="60" cy="60" r="52" fill="none" stroke="var(--color-surface)" stroke-width="10" />
          <circle
            cx="60"
            cy="60"
            r="52"
            fill="none"
            :stroke="color"
            stroke-width="10"
            stroke-linecap="round"
            :stroke-dasharray="ring.dash"
            :stroke-dashoffset="ring.offset"
            style="transition: stroke-dashoffset 0.6s ease"
          />
        </svg>
        <div class="absolute inset-0 flex flex-col items-center justify-center">
          <span class="text-3xl font-bold text-text-primary">{{ score ?? '—' }}</span>
          <span class="text-xs text-text-muted">/ 100</span>
        </div>
      </div>
      <div>
        <p class="text-lg font-semibold text-text-primary">{{ label }}</p>
        <p class="mt-1 text-sm text-text-muted">
          Your overall health index based on your passport and recent data.
        </p>
      </div>
    </div>
  </Card>
</template>
