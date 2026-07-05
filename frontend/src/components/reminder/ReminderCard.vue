<script setup lang="ts">
import {
  Pill,
  FlaskConical,
  Stethoscope,
  Dumbbell,
  Moon,
  Droplet,
  Syringe,
  Bell,
  Pencil,
  Trash2,
  Play,
  Pause,
  CheckCircle2,
} from 'lucide-vue-next';
import type { Component } from 'vue';
import { computed } from 'vue';
import { useI18n } from 'vue-i18n';
import Card from '@/components/ui/Card.vue';
import Badge from '@/components/ui/Badge.vue';
import Button from '@/components/ui/Button.vue';
import type { ReminderPublic, ReminderType } from '@/types/api';
import { priorityVariant } from '@/utils/enums';
import { formatDateTime } from '@/utils/format';

const props = defineProps<{ reminder: ReminderPublic; compact?: boolean }>();
const emit = defineEmits<{
  edit: [ReminderPublic];
  remove: [ReminderPublic];
  toggle: [ReminderPublic];
  complete: [ReminderPublic];
}>();

const { t, locale } = useI18n();

const icons: Record<ReminderType, Component> = {
  medication: Pill,
  lab: FlaskConical,
  doctor_visit: Stethoscope,
  exercise: Dumbbell,
  sleep: Moon,
  water: Droplet,
  vaccination: Syringe,
  custom: Bell,
};

const icon = computed(() => icons[props.reminder.reminder_type] ?? Bell);
</script>

<template>
  <Card :padded="false" class="p-4">
    <div class="flex items-start gap-3">
      <div
        class="flex h-10 w-10 shrink-0 items-center justify-center rounded-md bg-primary/15 text-primary"
      >
        <component :is="icon" class="h-5 w-5" />
      </div>
      <div class="min-w-0 flex-1">
        <div class="flex flex-wrap items-center gap-2">
          <h3 class="truncate font-semibold text-text-primary">{{ reminder.title }}</h3>
          <Badge :variant="priorityVariant(reminder.priority)">
            {{ t(`priority.${reminder.priority}`) }}
          </Badge>
          <Badge v-if="!reminder.active" variant="inactive">{{ t('reminders.paused') }}</Badge>
        </div>
        <p v-if="reminder.description" class="mt-0.5 line-clamp-1 text-sm text-text-muted">
          {{ reminder.description }}
        </p>
        <p class="mt-1 text-xs text-text-disabled">
          {{ formatDateTime(reminder.start_at, locale) }} · {{ reminder.schedule_type }}
        </p>
      </div>
    </div>

    <div v-if="!compact" class="mt-3 flex flex-wrap items-center gap-2 border-t border-divider pt-3">
      <Button size="sm" variant="ghost" @click="emit('complete', reminder)">
        <CheckCircle2 class="h-4 w-4" />{{ t('reminders.complete') }}
      </Button>
      <Button size="sm" variant="ghost" @click="emit('toggle', reminder)">
        <component :is="reminder.active ? Pause : Play" class="h-4 w-4" />
        {{ reminder.active ? t('reminders.pause') : t('reminders.resume') }}
      </Button>
      <Button size="sm" variant="ghost" @click="emit('edit', reminder)">
        <Pencil class="h-4 w-4" />{{ t('common.edit') }}
      </Button>
      <Button
        size="sm"
        variant="ghost"
        class="ms-auto !text-critical"
        @click="emit('remove', reminder)"
      >
        <Trash2 class="h-4 w-4" />
      </Button>
    </div>
  </Card>
</template>
