<script setup lang="ts">
import { useRouter } from 'vue-router';
import { useI18n } from 'vue-i18n';
import Button from '@/components/ui/Button.vue';
import Logo from '@/components/common/Logo.vue';

const router = useRouter();
const { t } = useI18n();
</script>

<template>
  <div class="flex min-h-screen flex-col items-center justify-center gap-6 bg-bg p-6 text-center">
    <Logo :size="44" />
    <p class="text-7xl font-bold text-primary">404</p>
    <div>
      <h1 class="text-xl font-semibold text-text-primary">{{ t('errors.notFound') }}</h1>
      <p class="mt-2 text-sm text-text-muted">{{ t('errors.notFoundHint') }}</p>
    </div>
    <Button @click="router.push('/dashboard')">{{ t('errors.goHome') }}</Button>
  </div>
</template>
