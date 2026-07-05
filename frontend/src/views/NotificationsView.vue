<script setup lang="ts">
import { computed } from 'vue';
import { useQuery, useMutation, useQueryClient } from '@tanstack/vue-query';
import { useI18n } from 'vue-i18n';
import { BellOff, Check, CheckCheck } from 'lucide-vue-next';
import Card from '@/components/ui/Card.vue';
import Button from '@/components/ui/Button.vue';
import Badge from '@/components/ui/Badge.vue';
import Skeleton from '@/components/ui/Skeleton.vue';
import EmptyState from '@/components/common/EmptyState.vue';
import ErrorState from '@/components/common/ErrorState.vue';
import PageHeader from '@/components/common/PageHeader.vue';
import { notificationApi } from '@/api/notification';
import { isUnavailable } from '@/composables/useApiError';
import { formatDateTime } from '@/utils/format';

const { t, locale } = useI18n();
const qc = useQueryClient();

const { data, isLoading, isError, error, refetch } = useQuery({
  queryKey: ['notifications', 'all'],
  queryFn: () => notificationApi.list(),
});
const degraded = computed(() => isUnavailable(error.value));

const markRead = useMutation({
  mutationFn: (id: string) => notificationApi.markRead(id),
  onSuccess: () => qc.invalidateQueries({ queryKey: ['notifications'] }),
});
const markAll = useMutation({
  mutationFn: () => notificationApi.markAllRead(),
  onSuccess: () => qc.invalidateQueries({ queryKey: ['notifications'] }),
});
</script>

<template>
  <div class="mx-auto max-w-2xl">
    <PageHeader :title="t('notifications.title')">
      <template #actions>
        <Button variant="secondary" :disabled="degraded" @click="markAll.mutate()">
          <CheckCheck class="h-4 w-4" />{{ t('notifications.markAll') }}
        </Button>
      </template>
    </PageHeader>

    <div v-if="isLoading" class="space-y-3">
      <Skeleton height="72px" /><Skeleton height="72px" />
    </div>
    <ErrorState v-else-if="isError && !degraded" @retry="refetch()" />
    <EmptyState
      v-else-if="degraded || (data?.length ?? 0) === 0"
      :icon="BellOff"
      :title="t('notifications.empty')"
      :description="t('notifications.emptyHint')"
    />

    <div v-else class="space-y-2">
      <Card
        v-for="n in data"
        :key="n.id"
        :padded="false"
        :class="['flex items-start gap-3 p-4', !n.read ? 'border-primary/40 bg-primary/5' : '']"
      >
        <div class="min-w-0 flex-1">
          <div class="flex items-center gap-2">
            <span v-if="!n.read" class="h-2 w-2 rounded-full bg-primary" />
            <h3 class="font-medium text-text-primary">{{ n.title }}</h3>
            <Badge variant="normal">{{ n.type }}</Badge>
          </div>
          <p v-if="n.body" class="mt-1 text-sm text-text-muted">{{ n.body }}</p>
          <p class="mt-1 text-xs text-text-disabled">{{ formatDateTime(n.created_at, locale) }}</p>
        </div>
        <Button v-if="!n.read" size="sm" variant="ghost" @click="markRead.mutate(n.id)">
          <Check class="h-4 w-4" />{{ t('notifications.markRead') }}
        </Button>
      </Card>
    </div>
  </div>
</template>
