<script setup lang="ts">
import { computed, ref } from 'vue';
import { useRouter } from 'vue-router';
import { useI18n } from 'vue-i18n';
import {
  MessageSquare,
  BellPlus,
  Upload,
  HeartPulse,
  FileText,
  Sparkles,
  AlertOctagon,
  ChevronRight,
} from 'lucide-vue-next';
import Card from '@/components/ui/Card.vue';
import Skeleton from '@/components/ui/Skeleton.vue';
import Alert from '@/components/ui/Alert.vue';
import EmptyState from '@/components/common/EmptyState.vue';
import PageHeader from '@/components/common/PageHeader.vue';
import HealthScoreCard from '@/components/dashboard/HealthScoreCard.vue';
import ReminderCard from '@/components/reminder/ReminderCard.vue';
import TrendChart from '@/components/charts/TrendChart.vue';
import { useDashboardSummary, useDashboardChart } from '@/features/dashboard/queries';
import { isUnavailable } from '@/composables/useApiError';
import { useAuthStore } from '@/stores/auth';
import { formatDateTime } from '@/utils/format';

const { t, locale } = useI18n();
const router = useRouter();
const auth = useAuthStore();

const { data, isLoading, isError, error } = useDashboardSummary();
const degraded = computed(() => isUnavailable(error.value));

const ranges = ['week', 'month', '6m', 'year', 'all'];
const range = ref('month');
const marker = ref('weight');
const chart = useDashboardChart(marker, range);
const chartDegraded = computed(() => isUnavailable(chart.error.value));

const chartLabels = computed(() => (chart.data.value?.points ?? []).map((p) => p.x));
const chartValues = computed(() => (chart.data.value?.points ?? []).map((p) => p.y));

const quickActions = [
  { icon: MessageSquare, key: 'startChat', to: '/chat' },
  { icon: BellPlus, key: 'addReminder', to: '/reminders' },
  { icon: Upload, key: 'uploadReport', to: '/uploads' },
  { icon: HeartPulse, key: 'viewPassport', to: '/passport' },
] as const;
</script>

<template>
  <div>
    <PageHeader
      :title="t('dashboard.title')"
      :subtitle="t('dashboard.greeting', { name: auth.user?.full_name ?? '' })"
    />

    <!-- Quick actions -->
    <div class="mb-6 grid grid-cols-2 gap-3 sm:grid-cols-4">
      <button
        v-for="action in quickActions"
        :key="action.key"
        class="flex items-center gap-3 rounded-lg border border-border bg-card p-4 text-start transition-colors hover:border-primary/60"
        @click="router.push(action.to)"
      >
        <div class="flex h-10 w-10 items-center justify-center rounded-md bg-primary/15 text-primary">
          <component :is="action.icon" class="h-5 w-5" />
        </div>
        <span class="text-sm font-medium text-text-primary">{{ t(`dashboard.${action.key}`) }}</span>
      </button>
    </div>

    <div v-if="isLoading" class="grid gap-5 lg:grid-cols-3">
      <Skeleton height="200px" />
      <Skeleton height="200px" />
      <Skeleton height="200px" />
    </div>

    <template v-else>
      <div class="grid gap-5 lg:grid-cols-3">
        <!-- Health score -->
        <HealthScoreCard :score="data?.health_score ?? null" />

        <!-- Risk alerts -->
        <Card>
          <div class="mb-3 flex items-center gap-2">
            <AlertOctagon class="h-4 w-4 text-critical" />
            <p class="text-sm font-medium text-text-muted">{{ t('dashboard.riskAlerts') }}</p>
          </div>
          <div v-if="(data?.risk_alerts?.length ?? 0) > 0" class="space-y-2">
            <Alert
              v-for="(risk, i) in data?.risk_alerts"
              :key="i"
              variant="critical"
              :title="risk.title"
            >
              {{ risk.description }}
            </Alert>
          </div>
          <p v-else class="py-6 text-center text-sm text-text-muted">
            {{ t('dashboard.noRisks') }}
          </p>
        </Card>

        <!-- Insights -->
        <Card>
          <div class="mb-3 flex items-center gap-2">
            <Sparkles class="h-4 w-4 text-secondary" />
            <p class="text-sm font-medium text-text-muted">{{ t('dashboard.insights') }}</p>
          </div>
          <div v-if="(data?.insights?.length ?? 0) > 0" class="space-y-3">
            <div
              v-for="(insight, i) in data?.insights"
              :key="i"
              class="rounded-md border border-divider bg-surface/50 p-3"
            >
              <p class="text-sm font-medium text-text-primary">{{ insight.title }}</p>
              <p v-if="insight.body" class="mt-1 text-xs text-text-muted">{{ insight.body }}</p>
            </div>
          </div>
          <p v-else class="py-6 text-center text-sm text-text-muted">
            {{ t('dashboard.noInsights') }}
          </p>
        </Card>
      </div>

      <!-- Trends -->
      <Card class="mt-5">
        <div class="mb-4 flex flex-wrap items-center justify-between gap-3">
          <p class="text-sm font-medium text-text-muted">{{ t('dashboard.trends') }}</p>
          <div class="flex gap-1 rounded-md border border-border p-1">
            <button
              v-for="r in ranges"
              :key="r"
              :class="[
                'rounded px-2.5 py-1 text-xs font-medium capitalize transition-colors',
                range === r ? 'bg-primary text-white' : 'text-text-muted hover:text-text-primary',
              ]"
              @click="range = r"
            >
              {{ r }}
            </button>
          </div>
        </div>
        <div v-if="chart.isLoading.value"><Skeleton height="280px" /></div>
        <EmptyState
          v-else-if="chartDegraded || chartValues.length === 0"
          :title="t('common.noData')"
          :description="t('dashboard.trends')"
        />
        <TrendChart
          v-else
          :labels="chartLabels"
          :values="chartValues"
          :unit="chart.data.value?.unit ?? ''"
        />
      </Card>

      <!-- Reminders -->
      <div class="mt-5 grid gap-5 lg:grid-cols-2">
        <Card>
          <div class="mb-3 flex items-center justify-between">
            <p class="text-sm font-medium text-text-muted">{{ t('dashboard.upcomingReminders') }}</p>
            <button
              class="flex items-center text-xs text-primary hover:underline"
              @click="router.push('/reminders')"
            >
              {{ t('common.view') }}<ChevronRight class="h-3 w-3" />
            </button>
          </div>
          <div v-if="(data?.upcoming_reminders?.length ?? 0) > 0" class="space-y-2">
            <ReminderCard
              v-for="r in data?.upcoming_reminders?.slice(0, 4)"
              :key="r.id"
              :reminder="r"
              compact
            />
          </div>
          <p v-else class="py-6 text-center text-sm text-text-muted">
            {{ t('dashboard.noReminders') }}
          </p>
        </Card>

        <!-- Recent uploads -->
        <Card>
          <div class="mb-3 flex items-center justify-between">
            <p class="text-sm font-medium text-text-muted">{{ t('dashboard.recentUploads') }}</p>
            <button
              class="flex items-center text-xs text-primary hover:underline"
              @click="router.push('/uploads')"
            >
              {{ t('common.view') }}<ChevronRight class="h-3 w-3" />
            </button>
          </div>
          <div v-if="(data?.recent_uploads?.length ?? 0) > 0" class="space-y-2">
            <div
              v-for="u in data?.recent_uploads?.slice(0, 5)"
              :key="u.id"
              class="flex items-center gap-3 rounded-md border border-divider p-2.5"
            >
              <FileText class="h-4 w-4 text-text-muted" />
              <span class="min-w-0 flex-1 truncate text-sm text-text-primary">{{ u.filename }}</span>
              <span class="text-xs text-text-disabled">{{ formatDateTime(u.created_at, locale) }}</span>
            </div>
          </div>
          <p v-else class="py-6 text-center text-sm text-text-muted">
            {{ t('dashboard.noUploads') }}
          </p>
        </Card>
      </div>

      <Alert v-if="degraded" variant="info" class="mt-5">
        {{ t('errors.unavailable') }}
      </Alert>
      <Alert v-else-if="isError" variant="warning" class="mt-5">
        {{ t('errors.loadFailed') }}
      </Alert>
    </template>
  </div>
</template>
