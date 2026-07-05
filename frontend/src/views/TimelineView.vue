<script setup lang="ts">
import { computed } from 'vue';
import { useQuery } from '@tanstack/vue-query';
import { useI18n } from 'vue-i18n';
import {
  Clock,
  Pill,
  FlaskConical,
  Stethoscope,
  FileText,
  Activity,
  Syringe,
} from 'lucide-vue-next';
import type { Component } from 'vue';
import Card from '@/components/ui/Card.vue';
import Badge from '@/components/ui/Badge.vue';
import Skeleton from '@/components/ui/Skeleton.vue';
import EmptyState from '@/components/common/EmptyState.vue';
import PageHeader from '@/components/common/PageHeader.vue';
import { dashboardApi } from '@/api/dashboard';
import { isUnavailable } from '@/composables/useApiError';
import { formatDateTime } from '@/utils/format';

const { t, locale } = useI18n();

const { data, isLoading, error } = useQuery({
  queryKey: ['timeline'],
  queryFn: () => dashboardApi.timeline(),
});
const degraded = computed(() => isUnavailable(error.value));

const icons: Record<string, Component> = {
  medication: Pill,
  lab: FlaskConical,
  lab_report: FlaskConical,
  doctor_visit: Stethoscope,
  diagnosis: Activity,
  symptom: Activity,
  upload: FileText,
  imaging: FileText,
  vaccination: Syringe,
  reminder: Clock,
};
function iconFor(type: string): Component {
  return icons[type] ?? Clock;
}
</script>

<template>
  <div>
    <PageHeader :title="t('timeline.title')" />

    <div v-if="isLoading" class="space-y-4">
      <Skeleton height="72px" /><Skeleton height="72px" /><Skeleton height="72px" />
    </div>

    <EmptyState
      v-else-if="degraded || (data?.length ?? 0) === 0"
      :icon="Clock"
      :title="t('timeline.empty')"
      :description="t('timeline.emptyHint')"
    />

    <div v-else class="relative ps-6">
      <div class="absolute bottom-2 start-[7px] top-2 w-px bg-divider" />
      <div v-for="event in data" :key="event.id" class="relative mb-4">
        <div
          class="absolute -start-6 top-3 flex h-4 w-4 items-center justify-center rounded-full border-2 border-primary bg-bg"
        />
        <Card :padded="false" class="p-4">
          <div class="flex items-start gap-3">
            <div
              class="flex h-9 w-9 shrink-0 items-center justify-center rounded-md bg-primary/15 text-primary"
            >
              <component :is="iconFor(event.type)" class="h-4 w-4" />
            </div>
            <div class="min-w-0 flex-1">
              <div class="flex items-center justify-between gap-2">
                <h3 class="font-medium text-text-primary">{{ event.title }}</h3>
                <Badge variant="normal">{{ event.type }}</Badge>
              </div>
              <p v-if="event.description" class="mt-1 text-sm text-text-muted">
                {{ event.description }}
              </p>
              <p class="mt-1 text-xs text-text-disabled">
                {{ formatDateTime(event.occurred_at, locale) }}
              </p>
            </div>
          </div>
        </Card>
      </div>
    </div>
  </div>
</template>
