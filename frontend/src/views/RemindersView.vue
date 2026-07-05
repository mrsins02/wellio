<script setup lang="ts">
import { reactive, ref } from 'vue';
import { useI18n } from 'vue-i18n';
import { Plus, BellRing } from 'lucide-vue-next';
import Button from '@/components/ui/Button.vue';
import Input from '@/components/ui/Input.vue';
import Select from '@/components/ui/Select.vue';
import Dialog from '@/components/ui/Dialog.vue';
import Skeleton from '@/components/ui/Skeleton.vue';
import EmptyState from '@/components/common/EmptyState.vue';
import ErrorState from '@/components/common/ErrorState.vue';
import PageHeader from '@/components/common/PageHeader.vue';
import ConfirmDialog from '@/components/common/ConfirmDialog.vue';
import ReminderCard from '@/components/reminder/ReminderCard.vue';
import { reminderApi } from '@/api/reminder';
import {
  useReminders,
  useCreateReminder,
  useUpdateReminder,
  useDeleteReminder,
} from '@/features/reminders/queries';
import { useToast } from '@/composables/useToast';
import { apiErrorMessage } from '@/composables/useApiError';
import type { ReminderPublic, ReminderType, ScheduleType, Priority } from '@/types/api';

const { t } = useI18n();
const toast = useToast();

const { data, isLoading, isError, refetch } = useReminders();
const createMut = useCreateReminder();
const updateMut = useUpdateReminder();
const deleteMut = useDeleteReminder();

const dialogOpen = ref(false);
const editingId = ref<string | null>(null);
const confirmTarget = ref<ReminderPublic | null>(null);

const emptyForm = () => ({
  title: '',
  description: '',
  reminder_type: 'medication' as ReminderType,
  schedule_type: 'daily' as ScheduleType,
  priority: 'medium' as Priority,
  interval_seconds: '' as string | number,
  start_at: new Date().toISOString().slice(0, 16),
  reason: '',
});
const form = reactive(emptyForm());

const typeOptions = [
  'medication',
  'lab',
  'doctor_visit',
  'exercise',
  'sleep',
  'water',
  'vaccination',
  'custom',
].map((v) => ({ value: v, label: v.replace('_', ' ') }));
const scheduleOptions = [
  'one_time',
  'hourly',
  'daily',
  'weekly',
  'monthly',
  'yearly',
  'custom_interval',
].map((v) => ({ value: v, label: v.replace('_', ' ') }));
const priorityOptions = (['low', 'medium', 'high', 'urgent'] as Priority[]).map((v) => ({
  value: v,
  label: t(`priority.${v}`),
}));

function openCreate() {
  editingId.value = null;
  Object.assign(form, emptyForm());
  dialogOpen.value = true;
}

function openEdit(r: ReminderPublic) {
  editingId.value = r.id;
  Object.assign(form, {
    title: r.title,
    description: r.description ?? '',
    reminder_type: r.reminder_type,
    schedule_type: r.schedule_type,
    priority: r.priority,
    interval_seconds: r.interval_seconds ?? '',
    start_at: r.start_at.slice(0, 16),
    reason: r.reason ?? '',
  });
  dialogOpen.value = true;
}

async function submit() {
  if (!form.title.trim()) {
    toast.error(t('reminders.name'));
    return;
  }
  try {
    if (editingId.value) {
      await updateMut.mutateAsync({
        id: editingId.value,
        payload: {
          title: form.title,
          description: form.description || null,
          reminder_type: form.reminder_type,
          priority: form.priority,
          reason: form.reason || null,
        },
      });
      toast.success(t('reminders.updated'));
    } else {
      await createMut.mutateAsync({
        title: form.title,
        description: form.description || null,
        reminder_type: form.reminder_type,
        schedule_type: form.schedule_type,
        priority: form.priority,
        interval_seconds:
          form.schedule_type === 'custom_interval' ? Number(form.interval_seconds) || 3600 : null,
        start_at: new Date(form.start_at).toISOString(),
        reason: form.reason || null,
        timezone: Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC',
      });
      toast.success(t('reminders.created'));
    }
    dialogOpen.value = false;
  } catch (err) {
    toast.error(t('common.somethingWrong'), apiErrorMessage(err));
  }
}

async function toggleActive(r: ReminderPublic) {
  await updateMut.mutateAsync({ id: r.id, payload: { active: !r.active } });
}

async function completeReminder(r: ReminderPublic) {
  try {
    await reminderApi.complete(r.id, new Date().toISOString());
    toast.success(t('reminders.completed'));
  } catch (err) {
    toast.error(t('common.somethingWrong'), apiErrorMessage(err));
  }
}

async function confirmDelete() {
  if (!confirmTarget.value) return;
  await deleteMut.mutateAsync(confirmTarget.value.id);
  toast.success(t('reminders.deleted'));
  confirmTarget.value = null;
}
</script>

<template>
  <div>
    <PageHeader :title="t('reminders.title')">
      <template #actions>
        <Button @click="openCreate"><Plus class="h-4 w-4" />{{ t('reminders.new') }}</Button>
      </template>
    </PageHeader>

    <div v-if="isLoading" class="grid gap-4 md:grid-cols-2">
      <Skeleton height="120px" /><Skeleton height="120px" />
    </div>
    <ErrorState v-else-if="isError" @retry="refetch()" />
    <EmptyState
      v-else-if="(data?.length ?? 0) === 0"
      :icon="BellRing"
      :title="t('reminders.empty')"
      :description="t('reminders.emptyHint')"
    >
      <template #action>
        <Button @click="openCreate"><Plus class="h-4 w-4" />{{ t('reminders.new') }}</Button>
      </template>
    </EmptyState>

    <div v-else class="grid gap-4 md:grid-cols-2">
      <ReminderCard
        v-for="r in data"
        :key="r.id"
        :reminder="r"
        @edit="openEdit"
        @toggle="toggleActive"
        @complete="completeReminder"
        @remove="confirmTarget = $event"
      />
    </div>

    <!-- Create/Edit dialog -->
    <Dialog
      :open="dialogOpen"
      :title="editingId ? t('reminders.edit') : t('reminders.new')"
      @close="dialogOpen = false"
    >
      <div class="space-y-4">
        <Input v-model="form.title" :label="t('reminders.name')" />
        <Input v-model="form.description" :label="t('common.optional')" />
        <div class="grid grid-cols-2 gap-4">
          <Select v-model="form.reminder_type as string" :label="t('reminders.type')" :options="typeOptions" />
          <Select
            v-model="form.schedule_type as string"
            :label="t('reminders.schedule')"
            :options="scheduleOptions"
            :disabled="!!editingId"
          />
        </div>
        <div class="grid grid-cols-2 gap-4">
          <Select v-model="form.priority as string" :label="t('reminders.priority')" :options="priorityOptions" />
          <Input
            v-if="form.schedule_type === 'custom_interval'"
            v-model="form.interval_seconds"
            type="number"
            :label="t('reminders.interval')"
          />
        </div>
        <Input v-if="!editingId" v-model="form.start_at" type="datetime-local" :label="t('reminders.startAt')" />
        <Input v-model="form.reason" :label="t('reminders.reason')" />
      </div>
      <template #footer>
        <Button variant="secondary" @click="dialogOpen = false">{{ t('common.cancel') }}</Button>
        <Button :loading="createMut.isPending.value || updateMut.isPending.value" @click="submit">
          {{ t('common.save') }}
        </Button>
      </template>
    </Dialog>

    <ConfirmDialog
      :open="!!confirmTarget"
      :title="t('reminders.confirmDelete')"
      danger
      :loading="deleteMut.isPending.value"
      @confirm="confirmDelete"
      @cancel="confirmTarget = null"
    />
  </div>
</template>
