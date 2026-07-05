<script setup lang="ts">
import { ref } from 'vue';
import { useField } from 'vee-validate';
import { z } from 'zod';
import { useRouter, useRoute } from 'vue-router';
import { useI18n } from 'vue-i18n';
import Button from '@/components/ui/Button.vue';
import Input from '@/components/ui/Input.vue';
import { useZodForm } from '@/composables/useZodForm';
import { useAuthStore } from '@/stores/auth';
import { useToast } from '@/composables/useToast';
import { apiErrorMessage } from '@/composables/useApiError';

const { t } = useI18n();
const router = useRouter();
const route = useRoute();
const auth = useAuthStore();
const toast = useToast();

const schema = z.object({
  username: z.string().min(1, 'Username is required'),
  password: z.string().min(1, 'Password is required'),
});

const { handleSubmit } = useZodForm(schema);
const { value: username, errorMessage: usernameError } = useField<string>('username');
const { value: password, errorMessage: passwordError } = useField<string>('password');

const loading = ref(false);

const onSubmit = handleSubmit(async (values) => {
  loading.value = true;
  try {
    await auth.login({ username: values.username, password: values.password });
    toast.success(t('auth.welcome'));
    const redirect = (route.query.redirect as string) || '/dashboard';
    router.push(redirect);
  } catch (err) {
    toast.error(t('auth.loginError'), apiErrorMessage(err));
  } finally {
    loading.value = false;
  }
});
</script>

<template>
  <div>
    <h1 class="text-2xl font-bold text-text-primary">{{ t('auth.loginTitle') }}</h1>
    <p class="mt-1.5 text-sm text-text-muted">{{ t('auth.loginSubtitle') }}</p>

    <form class="mt-8 space-y-4" @submit.prevent="onSubmit">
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
        autocomplete="current-password"
        :error="passwordError"
      />
      <Button type="submit" block :loading="loading">{{ t('auth.login') }}</Button>
    </form>

    <p class="mt-6 text-center text-sm text-text-muted">
      {{ t('auth.noAccount') }}
      <RouterLink to="/register" class="font-medium text-primary hover:underline">
        {{ t('auth.signUp') }}
      </RouterLink>
    </p>
  </div>
</template>
