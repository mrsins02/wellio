<script setup lang="ts">
import { computed } from 'vue';
import { Bell, Check } from 'lucide-vue-next';
import { useQuery, useMutation, useQueryClient } from '@tanstack/vue-query';
import { useRouter } from 'vue-router';
import { useI18n } from 'vue-i18n';
import Dropdown from '@/components/ui/Dropdown.vue';
import { notificationApi } from '@/api/notification';
import { isUnavailable } from '@/composables/useApiError';
import { formatDateTime } from '@/utils/format';

const { t, locale } = useI18n();
const router = useRouter();
const qc = useQueryClient();

const countQuery = useQuery({
  queryKey: ['notifications', 'unread-count'],
  queryFn: () => notificationApi.unreadCount(),
  refetchInterval: 60_000,
});

const listQuery = useQuery({
  queryKey: ['notifications', 'preview'],
  queryFn: () => notificationApi.list(),
});

const unread = computed(() => countQuery.data.value?.unread ?? 0);
const items = computed(() => (listQuery.data.value ?? []).slice(0, 6));
const degraded = computed(
  () => isUnavailable(countQuery.error.value) || isUnavailable(listQuery.error.value),
);

const markAll = useMutation({
  mutationFn: () => notificationApi.markAllRead(),
  onSuccess: () => {
    qc.invalidateQueries({ queryKey: ['notifications'] });
  },
});
</script>

<template>
  <Dropdown>
    <template #trigger>
      <button
        class="relative flex h-9 w-9 items-center justify-center rounded-md text-text-secondary hover:bg-surface hover:text-text-primary"
        :aria-label="t('nav.notifications')"
      >
        <Bell class="h-5 w-5" />
        <span
          v-if="unread > 0 && !degraded"
          class="absolute -end-0.5 -top-0.5 flex h-4 min-w-4 items-center justify-center rounded-full bg-critical px-1 text-[10px] font-bold text-white"
        >
          {{ unread > 9 ? '9+' : unread }}
        </span>
      </button>
    </template>
    <template #content>
      <div class="w-80" @click.stop>
        <div class="flex items-center justify-between border-b border-divider px-3 py-2">
          <span class="text-sm font-semibold text-text-primary">{{ t('notifications.title') }}</span>
          <button
            v-if="unread > 0 && !degraded"
            class="flex items-center gap-1 text-xs text-primary hover:underline"
            @click="markAll.mutate()"
          >
            <Check class="h-3 w-3" />{{ t('notifications.markAll') }}
          </button>
        </div>
        <div class="max-h-80 overflow-y-auto">
          <p v-if="degraded" class="px-3 py-6 text-center text-sm text-text-muted">
            {{ t('notifications.empty') }}
          </p>
          <p v-else-if="items.length === 0" class="px-3 py-6 text-center text-sm text-text-muted">
            {{ t('notifications.empty') }}
          </p>
          <div
            v-for="n in items"
            :key="n.id"
            :class="['border-b border-divider/60 px-3 py-2.5', !n.read ? 'bg-primary/5' : '']"
          >
            <p class="text-sm font-medium text-text-primary">{{ n.title }}</p>
            <p v-if="n.body" class="mt-0.5 line-clamp-2 text-xs text-text-muted">{{ n.body }}</p>
            <p class="mt-1 text-[11px] text-text-disabled">
              {{ formatDateTime(n.created_at, locale) }}
            </p>
          </div>
        </div>
        <button
          class="w-full border-t border-divider px-3 py-2 text-center text-sm text-primary hover:bg-surface"
          @click="router.push('/notifications')"
        >
          {{ t('common.view') }}
        </button>
      </div>
    </template>
  </Dropdown>
</template>
