<script setup lang="ts">
import { ref } from 'vue';
import { useField } from 'vee-validate';
import { z } from 'zod';
import { useRouter } from 'vue-router';
import { useI18n } from 'vue-i18n';
import Button from '@/components/ui/Button.vue';
import Input from '@/components/ui/Input.vue';
import { useZodForm } from '@/composables/useZodForm';
import { useAuthStore } from '@/stores/auth';
import { useToast } from '@/composables/useToast';
import { apiErrorMessage } from '@/composables/useApiError';

const { t } = useI18n();
const router = useRouter();
const auth = useAuthStore();
const toast = useToast();

// Mirror backend constraints (constants.py): username 3-32 [a-zA-Z0-9_.-],
// password 10-128 with a non-alphanumeric mix.
const schema = z.object({
  full_name: z.string().min(1, 'Full name is required').max(120),
  username: z
    .string()
    .min(3, 'At least 3 characters')
    .max(32)
    .regex(/^[a-zA-Z0-9_.-]+$/, 'Only letters, numbers, . _ -'),
  password: z
    .string()
    .min(10, 'At least 10 characters')
    .max(128)
    .refine((v) => !/^[a-zA-Z]+$/.test(v) && !/^\d+$/.test(v), 'Mix letters with numbers/symbols'),
});

const { handleSubmit } = useZodForm(schema);
const { value: fullName, errorMessage: fullNameError } = useField<string>('full_name');
const { value: username, errorMessage: usernameError } = useField<string>('username');
const { value: password, errorMessage: passwordError } = useField<string>('password');

const loading = ref(false);

const onSubmit = handleSubmit(async (values) => {
  loading.value = true;
  try {
    await auth.register({
      full_name: values.full_name,
      username: values.username,
      password: values.password,
    });
    toast.success(t('auth.welcome'));
    router.push('/dashboard');
  } catch (err) {
    toast.error(t('auth.registerError'), apiErrorMessage(err));
  } finally {
    loading.value = false;
  }
});
</script>

<template>
  <div>
    <h1 class="text-2xl font-bold text-text-primary">{{ t('auth.registerTitle') }}</h1>
    <p class="mt-1.5 text-sm text-text-muted">{{ t('auth.registerSubtitle') }}</p>

    <form class="mt-8 space-y-4" @submit.prevent="onSubmit">
      <Input
        id="full_name"
        v-model="fullName"
        :label="t('auth.fullName')"
        autocomplete="name"
        :error="fullNameError"
      />
      <Input
        id="username"
        v-model="username"
        :label="t('auth.username')"
        autocomplete="username"
        :error="usernameError"
      />
      <Input
        id="password"
        v-model="password"
        type="password"
        :label="t('auth.password')"
        autocomplete="new-password"
        :error="passwordError"
        :hint="!passwordError ? '10+ characters, mix letters and numbers/symbols' : undefined"
      />
      <Button type="submit" block :loading="loading">{{ t('auth.register') }}</Button>
    </form>

    <p class="mt-6 text-center text-sm text-text-muted">
      {{ t('auth.haveAccount') }}
      <RouterLink to="/login" class="font-medium text-primary hover:underline">
        {{ t('auth.signIn') }}
      </RouterLink>
    </p>
  </div>
</template>
