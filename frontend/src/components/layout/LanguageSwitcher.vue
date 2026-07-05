<script setup lang="ts">
import { Languages } from 'lucide-vue-next';
import { useI18n } from 'vue-i18n';
import { useUiStore } from '@/stores/ui';
import Dropdown from '@/components/ui/Dropdown.vue';
import type { Language } from '@/types/api';

const { locale } = useI18n();
const ui = useUiStore();

const languages: { code: Language; label: string }[] = [
  { code: 'en', label: 'English' },
  { code: 'fa', label: 'فارسی' },
];

function select(code: Language) {
  locale.value = code;
  ui.setLanguage(code);
}
</script>

<template>
  <Dropdown>
    <template #trigger>
      <button
        class="flex h-9 items-center gap-1.5 rounded-md border border-border px-3 text-sm text-text-secondary hover:bg-surface"
        aria-label="Change language"
      >
        <Languages class="h-4 w-4" />
        <span class="uppercase">{{ locale }}</span>
      </button>
    </template>
    <template #content>
      <button
        v-for="lang in languages"
        :key="lang.code"
        :class="[
          'flex w-full items-center rounded px-3 py-2 text-sm hover:bg-surface',
          locale === lang.code ? 'text-primary' : 'text-text-secondary',
        ]"
        @click="select(lang.code)"
      >
        {{ lang.label }}
      </button>
    </template>
  </Dropdown>
</template>
