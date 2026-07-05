<script setup lang="ts">
import { AlertTriangle } from 'lucide-vue-next';
import Button from '@/components/ui/Button.vue';
import { useI18n } from 'vue-i18n';

defineProps<{ message?: string }>();
const emit = defineEmits<{ retry: [] }>();
const { t } = useI18n();
</script>

<template>
  <div class="flex flex-col items-center justify-center gap-3 px-6 py-14 text-center">
    <div class="flex h-14 w-14 items-center justify-center rounded-full bg-critical/15">
      <AlertTriangle class="h-7 w-7 text-critical" />
    </div>
    <h3 class="text-base font-semibold text-text-primary">{{ t('common.somethingWrong') }}</h3>
    <p class="max-w-sm text-sm text-text-muted">{{ message || t('common.tryAgain') }}</p>
    <Button variant="secondary" size="sm" @click="emit('retry')">{{ t('common.retry') }}</Button>
  </div>
</template>
