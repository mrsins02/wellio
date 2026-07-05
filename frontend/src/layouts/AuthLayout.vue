<script setup lang="ts">
import Logo from '@/components/common/Logo.vue';
import LanguageSwitcher from '@/components/layout/LanguageSwitcher.vue';
import { useI18n } from 'vue-i18n';

const { t } = useI18n();
</script>

<template>
  <div class="grid min-h-screen lg:grid-cols-2">
    <!-- Brand panel -->
    <div
      class="relative hidden flex-col justify-between overflow-hidden bg-bg-secondary p-12 lg:flex"
    >
      <div
        class="pointer-events-none absolute -right-24 -top-24 h-96 w-96 rounded-full bg-primary/20 blur-3xl"
      />
      <div
        class="pointer-events-none absolute -bottom-24 -left-24 h-96 w-96 rounded-full bg-secondary/20 blur-3xl"
      />
      <Logo :size="40" />
      <div class="relative max-w-md">
        <h2 class="text-4xl font-bold leading-tight text-text-primary">
          {{ t('app.tagline') }}
        </h2>
        <p class="mt-4 text-text-muted">
          Track your health, understand your labs, and get personalized guidance — all in one calm,
          private place.
        </p>
      </div>
      <p class="relative text-xs text-text-disabled">© {{ new Date().getFullYear() }} Wellio</p>
    </div>

    <!-- Form panel -->
    <div class="flex flex-col">
      <div class="flex items-center justify-between p-6">
        <div class="lg:hidden"><Logo /></div>
        <div class="ms-auto"><LanguageSwitcher /></div>
      </div>
      <div class="flex flex-1 items-center justify-center p-6">
        <div class="w-full max-w-sm">
          <RouterView />
        </div>
      </div>
    </div>
  </div>
</template>
