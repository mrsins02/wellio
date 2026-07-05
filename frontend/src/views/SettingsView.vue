<script setup lang="ts">
import { reactive, ref, watch } from 'vue';
import { useQuery, useMutation, useQueryClient } from '@tanstack/vue-query';
import { useRouter } from 'vue-router';
import { useI18n } from 'vue-i18n';
import { Download, Trash2, Save } from 'lucide-vue-next';
import Card from '@/components/ui/Card.vue';
import Button from '@/components/ui/Button.vue';
import Select from '@/components/ui/Select.vue';
import Input from '@/components/ui/Input.vue';
import Alert from '@/components/ui/Alert.vue';
import Skeleton from '@/components/ui/Skeleton.vue';
import PageHeader from '@/components/common/PageHeader.vue';
import ConfirmDialog from '@/components/common/ConfirmDialog.vue';
import { userApi } from '@/api/user';
import { useAuthStore } from '@/stores/auth';
import { useToast } from '@/composables/useToast';
import { apiErrorMessage } from '@/composables/useApiError';
import type { UnitSystem, UserSettingsUpdate } from '@/types/api';

const { t } = useI18n();
const qc = useQueryClient();
const toast = useToast();
const auth = useAuthStore();
const router = useRouter();

const { data, isLoading } = useQuery({
  queryKey: ['settings'],
  queryFn: () => userApi.getSettings(),
});

const form = reactive({
  timezone: 'UTC',
  units: 'metric' as UnitSystem,
  dark_mode: true,
  email: true,
  push: true,
  reminders: true,
  ai_suggestions: true,
});

watch(
  data,
  (s) => {
    if (s) {
      form.timezone = s.timezone;
      form.units = s.units;
      form.dark_mode = s.dark_mode;
      const notif = s.notification_settings as Record<string, boolean>;
      form.email = notif.email ?? true;
      form.push = notif.push ?? true;
      form.reminders = notif.reminders ?? true;
      const ai = s.ai_preferences as Record<string, boolean>;
      form.ai_suggestions = ai.suggestions ?? true;
    }
  },
  { immediate: true },
);

const unitOptions = [
  { value: 'metric', label: t('settings.metric') },
  { value: 'imperial', label: t('settings.imperial') },
];

const mutation = useMutation({
  mutationFn: (payload: UserSettingsUpdate) => userApi.updateSettings(payload),
  onSuccess: () => {
    qc.invalidateQueries({ queryKey: ['settings'] });
    toast.success(t('settings.saved'));
  },
  onError: (err) => toast.error(t('common.somethingWrong'), apiErrorMessage(err)),
});

function save() {
  mutation.mutate({
    timezone: form.timezone,
    units: form.units,
    dark_mode: form.dark_mode,
    notification_settings: { email: form.email, push: form.push, reminders: form.reminders },
    ai_preferences: { suggestions: form.ai_suggestions },
  });
}

function exportData() {
  const payload = JSON.stringify({ user: auth.user, settings: data.value }, null, 2);
  const blob = new Blob([payload], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'wellio-data.json';
  a.click();
  URL.revokeObjectURL(url);
}

const confirmDelete = ref(false);
const deleteMut = useMutation({
  mutationFn: () => userApi.deleteMe(),
  onSuccess: async () => {
    toast.success(t('settings.accountDeleted'));
    await auth.logout();
    router.push('/login');
  },
  onError: (err) => toast.error(t('common.somethingWrong'), apiErrorMessage(err)),
});

const toggles = [
  { key: 'email', label: 'emailNotifs' },
  { key: 'push', label: 'pushNotifs' },
  { key: 'reminders', label: 'reminderNotifs' },
] as const;
</script>

<template>
  <div class="mx-auto max-w-2xl">
    <PageHeader :title="t('settings.title')" />

    <div v-if="isLoading" class="space-y-4"><Skeleton height="180px" /><Skeleton height="180px" /></div>

    <template v-else>
      <!-- General -->
      <Card class="mb-5">
        <h2 class="mb-4 text-base font-semibold text-text-primary">{{ t('settings.general') }}</h2>
        <div class="grid gap-4 sm:grid-cols-2">
          <Input v-model="form.timezone" :label="t('settings.timezone')" />
          <Select v-model="form.units as string" :label="t('settings.units')" :options="unitOptions" />
        </div>
        <label class="mt-4 flex items-center justify-between">
          <span class="text-sm text-text-secondary">{{ t('settings.darkMode') }}</span>
          <input v-model="form.dark_mode" type="checkbox" class="h-5 w-5 accent-primary" />
        </label>
      </Card>

      <!-- Notifications -->
      <Card class="mb-5">
        <h2 class="mb-4 text-base font-semibold text-text-primary">{{ t('settings.notifications') }}</h2>
        <div class="space-y-3">
          <label v-for="tog in toggles" :key="tog.key" class="flex items-center justify-between">
            <span class="text-sm text-text-secondary">{{ t(`settings.${tog.label}`) }}</span>
            <input v-model="form[tog.key]" type="checkbox" class="h-5 w-5 accent-primary" />
          </label>
        </div>
      </Card>

      <!-- AI -->
      <Card class="mb-5">
        <h2 class="mb-4 text-base font-semibold text-text-primary">{{ t('settings.ai') }}</h2>
        <label class="flex items-center justify-between">
          <span class="text-sm text-text-secondary">{{ t('settings.aiSuggestions') }}</span>
          <input v-model="form.ai_suggestions" type="checkbox" class="h-5 w-5 accent-primary" />
        </label>
      </Card>

      <div class="mb-5 flex justify-end">
        <Button :loading="mutation.isPending.value" @click="save">
          <Save class="h-4 w-4" />{{ t('common.save') }}
        </Button>
      </div>

      <!-- Data -->
      <Card class="mb-5">
        <h2 class="mb-4 text-base font-semibold text-text-primary">{{ t('settings.data') }}</h2>
        <Button variant="secondary" @click="exportData">
          <Download class="h-4 w-4" />{{ t('settings.exportData') }}
        </Button>
      </Card>

      <!-- Danger zone -->
      <Card class="border-critical/40">
        <h2 class="mb-2 text-base font-semibold text-critical">{{ t('settings.deleteAccount') }}</h2>
        <Alert variant="critical" class="mb-4">{{ t('settings.deleteWarning') }}</Alert>
        <Button variant="danger" @click="confirmDelete = true">
          <Trash2 class="h-4 w-4" />{{ t('settings.deleteAccount') }}
        </Button>
      </Card>
    </template>

    <ConfirmDialog
      :open="confirmDelete"
      :title="t('settings.confirmDelete')"
      :message="t('settings.deleteWarning')"
      danger
      :loading="deleteMut.isPending.value"
      @confirm="deleteMut.mutate()"
      @cancel="confirmDelete = false"
    />
  </div>
</template>
