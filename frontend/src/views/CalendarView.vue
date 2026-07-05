<script setup lang="ts">
import { computed, ref } from 'vue';
import { useQuery } from '@tanstack/vue-query';
import { useI18n } from 'vue-i18n';
import { ChevronLeft, ChevronRight, CalendarDays } from 'lucide-vue-next';
import Card from '@/components/ui/Card.vue';
import Button from '@/components/ui/Button.vue';
import Badge from '@/components/ui/Badge.vue';
import Tabs from '@/components/ui/Tabs.vue';
import Skeleton from '@/components/ui/Skeleton.vue';
import EmptyState from '@/components/common/EmptyState.vue';
import PageHeader from '@/components/common/PageHeader.vue';
import { calendarApi } from '@/api/reminder';
import { formatTime, formatDate } from '@/utils/format';
import type { CalendarItemPublic } from '@/types/api';

const { t, locale } = useI18n();

const cursor = ref(new Date());
const view = ref<'month' | 'agenda'>('month');

const range = computed(() => {
  const start = new Date(cursor.value.getFullYear(), cursor.value.getMonth(), 1);
  const end = new Date(cursor.value.getFullYear(), cursor.value.getMonth() + 1, 0, 23, 59, 59);
  return { start: start.toISOString(), end: end.toISOString() };
});

const { data, isLoading } = useQuery({
  queryKey: computed(() => ['calendar', range.value.start, range.value.end]),
  queryFn: () => calendarApi.window(range.value.start, range.value.end),
});

const items = computed<CalendarItemPublic[]>(() => data.value ?? []);

const monthLabel = computed(() =>
  new Intl.DateTimeFormat(locale.value === 'fa' ? 'fa-IR' : 'en-US', {
    month: 'long',
    year: 'numeric',
  }).format(cursor.value),
);

const weekdays = computed(() => {
  const fmt = new Intl.DateTimeFormat(locale.value === 'fa' ? 'fa-IR' : 'en-US', { weekday: 'short' });
  return Array.from({ length: 7 }, (_, i) => fmt.format(new Date(2024, 0, 7 + i)));
});

interface Cell {
  date: Date | null;
  events: CalendarItemPublic[];
}

const cells = computed<Cell[]>(() => {
  const year = cursor.value.getFullYear();
  const month = cursor.value.getMonth();
  const firstDay = new Date(year, month, 1).getDay();
  const daysInMonth = new Date(year, month + 1, 0).getDate();
  const result: Cell[] = [];
  for (let i = 0; i < firstDay; i++) result.push({ date: null, events: [] });
  for (let d = 1; d <= daysInMonth; d++) {
    const date = new Date(year, month, d);
    const events = items.value.filter((e) => {
      const ed = new Date(e.starts_at);
      return ed.getFullYear() === year && ed.getMonth() === month && ed.getDate() === d;
    });
    result.push({ date, events });
  }
  return result;
});

const sortedAgenda = computed(() =>
  [...items.value].sort((a, b) => +new Date(a.starts_at) - +new Date(b.starts_at)),
);

function shift(delta: number) {
  cursor.value = new Date(cursor.value.getFullYear(), cursor.value.getMonth() + delta, 1);
}
function today() {
  cursor.value = new Date();
}
function isToday(date: Date | null) {
  if (!date) return false;
  const n = new Date();
  return (
    date.getFullYear() === n.getFullYear() &&
    date.getMonth() === n.getMonth() &&
    date.getDate() === n.getDate()
  );
}
function eventColor(type: string): 'normal' | 'success' | 'warning' | 'critical' | 'info' {
  if (type.includes('medication')) return 'success';
  if (type.includes('doctor') || type.includes('appointment')) return 'info';
  if (type.includes('lab')) return 'warning';
  return 'normal';
}
</script>

<template>
  <div>
    <PageHeader :title="t('calendar.title')">
      <template #actions>
        <Tabs
          v-model="view"
          :tabs="[
            { value: 'month', label: t('calendar.month') },
            { value: 'agenda', label: t('calendar.agenda') },
          ]"
        />
      </template>
    </PageHeader>

    <Card>
      <div class="mb-4 flex items-center justify-between">
        <h2 class="text-lg font-semibold text-text-primary">{{ monthLabel }}</h2>
        <div class="flex items-center gap-1">
          <Button size="icon" variant="ghost" :aria-label="t('calendar.prev')" @click="shift(-1)">
            <ChevronLeft class="h-4 w-4" />
          </Button>
          <Button size="sm" variant="secondary" @click="today">{{ t('calendar.today') }}</Button>
          <Button size="icon" variant="ghost" :aria-label="t('calendar.next')" @click="shift(1)">
            <ChevronRight class="h-4 w-4" />
          </Button>
        </div>
      </div>

      <div v-if="isLoading"><Skeleton height="400px" /></div>

      <!-- Month view -->
      <div v-else-if="view === 'month'">
        <div class="mb-2 grid grid-cols-7 gap-1">
          <div
            v-for="wd in weekdays"
            :key="wd"
            class="py-1 text-center text-xs font-medium text-text-muted"
          >
            {{ wd }}
          </div>
        </div>
        <div class="grid grid-cols-7 gap-1">
          <div
            v-for="(cell, i) in cells"
            :key="i"
            :class="[
              'min-h-[84px] rounded-md border p-1.5',
              cell.date ? 'border-divider bg-surface/30' : 'border-transparent',
              isToday(cell.date) ? '!border-primary' : '',
            ]"
          >
            <template v-if="cell.date">
              <span
                :class="[
                  'text-xs font-medium',
                  isToday(cell.date) ? 'text-primary' : 'text-text-muted',
                ]"
                >{{ cell.date.getDate() }}</span
              >
              <div class="mt-1 space-y-1">
                <div
                  v-for="(ev, j) in cell.events.slice(0, 3)"
                  :key="j"
                  class="truncate rounded bg-primary/15 px-1 py-0.5 text-[10px] text-primary"
                  :title="ev.title"
                >
                  {{ ev.title }}
                </div>
                <span v-if="cell.events.length > 3" class="text-[10px] text-text-disabled">
                  +{{ cell.events.length - 3 }}
                </span>
              </div>
            </template>
          </div>
        </div>
      </div>

      <!-- Agenda view -->
      <div v-else>
        <EmptyState
          v-if="sortedAgenda.length === 0"
          :icon="CalendarDays"
          :title="t('calendar.empty')"
        />
        <div v-else class="space-y-2">
          <div
            v-for="(ev, i) in sortedAgenda"
            :key="i"
            class="flex items-center gap-3 rounded-md border border-divider p-3"
          >
            <div class="w-24 shrink-0 text-sm text-text-muted">
              {{ formatDate(ev.starts_at, locale) }}<br />
              <span class="text-xs">{{ formatTime(ev.starts_at, locale) }}</span>
            </div>
            <span class="flex-1 font-medium text-text-primary">{{ ev.title }}</span>
            <Badge :variant="eventColor(ev.event_type)">{{ ev.event_type }}</Badge>
          </div>
        </div>
      </div>
    </Card>
  </div>
</template>
