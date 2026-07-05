<script setup lang="ts">
import Dialog from '@/components/ui/Dialog.vue';
import Button from '@/components/ui/Button.vue';
import { useI18n } from 'vue-i18n';

withDefaults(
  defineProps<{ open: boolean; title: string; message?: string; danger?: boolean; loading?: boolean }>(),
  { danger: false, loading: false },
);
const emit = defineEmits<{ confirm: []; cancel: [] }>();
const { t } = useI18n();
</script>

<template>
  <Dialog :open="open" :title="title" @close="emit('cancel')">
    <p class="text-sm text-text-secondary">{{ message }}</p>
    <template #footer>
      <Button variant="secondary" @click="emit('cancel')">{{ t('common.cancel') }}</Button>
      <Button :variant="danger ? 'danger' : 'primary'" :loading="loading" @click="emit('confirm')">
        {{ t('common.confirm') }}
      </Button>
    </template>
  </Dialog>
</template>
