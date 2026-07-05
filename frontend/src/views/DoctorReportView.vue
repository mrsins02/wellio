<script setup lang="ts">
import { computed, ref } from 'vue';
import { useQuery } from '@tanstack/vue-query';
import { useI18n } from 'vue-i18n';
import { FileText, Printer, RefreshCw } from 'lucide-vue-next';
import Card from '@/components/ui/Card.vue';
import Button from '@/components/ui/Button.vue';
import Skeleton from '@/components/ui/Skeleton.vue';
import EmptyState from '@/components/common/EmptyState.vue';
import PageHeader from '@/components/common/PageHeader.vue';
import { doctorApi } from '@/api/doctor';
import { isUnavailable } from '@/composables/useApiError';
import { useAuthStore } from '@/stores/auth';
import { renderMarkdown } from '@/utils/markdown';
import { formatDate } from '@/utils/format';

const { t, locale } = useI18n();
const auth = useAuthStore();
const enabled = ref(false);

const { data, isLoading, isFetching, error, refetch } = useQuery({
  queryKey: ['doctor', 'report'],
  queryFn: () => doctorApi.report(),
  enabled,
});
const degraded = computed(() => isUnavailable(error.value));

function generate() {
  enabled.value = true;
  refetch();
}

function printReport() {
  window.print();
}
</script>

<template>
  <div>
    <PageHeader :title="t('doctor.title')">
      <template #actions>
        <Button
          v-if="data && !degraded"
          variant="secondary"
          class="no-print"
          @click="printReport"
        >
          <Printer class="h-4 w-4" />{{ t('common.print') }}
        </Button>
        <Button class="no-print" :loading="isFetching" @click="generate">
          <RefreshCw class="h-4 w-4" />{{ t('doctor.generate') }}
        </Button>
      </template>
    </PageHeader>

    <div v-if="enabled && isLoading"><Skeleton height="400px" /></div>

    <EmptyState
      v-else-if="!enabled || degraded"
      :icon="FileText"
      :title="t('doctor.empty')"
      :description="t('doctor.emptyHint')"
    >
      <template #action>
        <Button class="no-print" @click="generate">{{ t('doctor.generate') }}</Button>
      </template>
    </EmptyState>

    <!-- Printable A4 report -->
    <Card v-else-if="data" class="mx-auto max-w-3xl bg-white text-slate-900 print:shadow-none">
      <div class="flex items-center justify-between border-b border-slate-200 pb-4">
        <div>
          <h1 class="text-2xl font-bold">Medical Summary</h1>
          <p class="text-sm text-slate-500">{{ auth.user?.full_name }}</p>
        </div>
        <div class="text-end text-sm text-slate-500">
          <p class="font-semibold text-slate-700">Wellio</p>
          <p>{{ formatDate(data.generated_at ?? new Date().toISOString(), locale) }}</p>
        </div>
      </div>

      <div class="prose-report mt-6" v-html="renderMarkdown(data.summary)" />

      <div v-if="data.sections?.length" class="mt-6 space-y-4">
        <section v-for="(sec, i) in data.sections" :key="i">
          <h2 class="text-lg font-semibold text-slate-800">{{ sec.title }}</h2>
          <div class="prose-report mt-1" v-html="renderMarkdown(sec.content)" />
        </section>
      </div>

      <p class="mt-8 border-t border-slate-200 pt-4 text-xs text-slate-400">
        {{ t('doctor.printedBy') }} · {{ formatDate(new Date().toISOString(), locale) }}
      </p>
    </Card>
  </div>
</template>

<style scoped>
.prose-report :deep(p) {
  margin: 0.5rem 0;
  line-height: 1.6;
}
.prose-report :deep(ul),
.prose-report :deep(ol) {
  margin: 0.5rem 0;
  padding-inline-start: 1.5rem;
}
.prose-report :deep(h1),
.prose-report :deep(h2),
.prose-report :deep(h3) {
  font-weight: 600;
  margin: 0.75rem 0 0.25rem;
}
</style>
