<script setup lang="ts">
import { reactive, watch } from 'vue';
import { useMutation, useQueryClient } from '@tanstack/vue-query';
import { useI18n } from 'vue-i18n';
import { Save } from 'lucide-vue-next';
import Card from '@/components/ui/Card.vue';
import Button from '@/components/ui/Button.vue';
import Input from '@/components/ui/Input.vue';
import Select from '@/components/ui/Select.vue';
import Avatar from '@/components/ui/Avatar.vue';
import PageHeader from '@/components/common/PageHeader.vue';
import { userApi } from '@/api/user';
import { useAuthStore } from '@/stores/auth';
import { useUiStore } from '@/stores/ui';
import { useToast } from '@/composables/useToast';
import { apiErrorMessage } from '@/composables/useApiError';
import type { Language, UserUpdate } from '@/types/api';

const { t, locale } = useI18n();
const auth = useAuthStore();
const ui = useUiStore();
const toast = useToast();
const qc = useQueryClient();

const form = reactive({
  full_name: '',
  country_code: '',
  language: 'en' as Language,
});

watch(
  () => auth.user,
  (u) => {
    if (u) {
      form.full_name = u.full_name;
      form.country_code = u.country_code ?? '';
      form.language = u.language;
    }
  },
  { immediate: true },
);

const languageOptions = [
  { value: 'en', label: 'English' },
  { value: 'fa', label: 'فارسی' },
];

const mutation = useMutation({
  mutationFn: (payload: UserUpdate) => userApi.updateMe(payload),
  onSuccess: async (user) => {
    auth.user = user;
    qc.invalidateQueries({ queryKey: ['user'] });
    if (user.language !== locale.value) {
      locale.value = user.language;
      ui.setLanguage(user.language);
    }
    toast.success(t('profile.saved'));
  },
  onError: (err) => toast.error(t('common.somethingWrong'), apiErrorMessage(err)),
});

function save() {
  mutation.mutate({
    full_name: form.full_name,
    country_code: form.country_code || null,
    language: form.language,
  });
}
</script>

<template>
  <div class="mx-auto max-w-2xl">
    <PageHeader :title="t('profile.title')" />

    <Card>
      <div class="mb-6 flex items-center gap-4">
        <Avatar :name="auth.user?.full_name" size="lg" />
        <div>
          <p class="text-lg font-semibold text-text-primary">{{ auth.user?.full_name }}</p>
          <p class="text-sm text-text-muted">@{{ auth.user?.username }}</p>
        </div>
      </div>

      <div class="space-y-4">
        <Input v-model="form.full_name" :label="t('profile.fullName')" />
        <Input :model-value="auth.user?.username" :label="t('profile.username')" disabled />
        <Input v-model="form.country_code" :label="t('profile.country')" placeholder="US" />
        <Select v-model="form.language as string" :label="t('profile.language')" :options="languageOptions" />
      </div>

      <div class="mt-6 flex justify-end">
        <Button :loading="mutation.isPending.value" @click="save">
          <Save class="h-4 w-4" />{{ t('common.save') }}
        </Button>
      </div>
    </Card>
  </div>
</template>
