<script setup lang="ts">
import { ref } from 'vue';
import { useQuery, useMutation, useQueryClient } from '@tanstack/vue-query';
import { useI18n } from 'vue-i18n';
import { UploadCloud, FileText, Trash2, Image as ImageIcon } from 'lucide-vue-next';
import Card from '@/components/ui/Card.vue';
import Badge from '@/components/ui/Badge.vue';
import Progress from '@/components/ui/Progress.vue';
import Skeleton from '@/components/ui/Skeleton.vue';
import EmptyState from '@/components/common/EmptyState.vue';
import ErrorState from '@/components/common/ErrorState.vue';
import PageHeader from '@/components/common/PageHeader.vue';
import ConfirmDialog from '@/components/common/ConfirmDialog.vue';
import { uploadApi } from '@/api/upload';
import { useToast } from '@/composables/useToast';
import { apiErrorMessage } from '@/composables/useApiError';
import { formatDateTime, formatFileSize } from '@/utils/format';
import type { UploadItem } from '@/types/api';

const { t, locale } = useI18n();
const qc = useQueryClient();
const toast = useToast();

const { data, isLoading, isError, refetch } = useQuery({
  queryKey: ['uploads'],
  queryFn: () => uploadApi.list(),
});

const dragging = ref(false);
const progress = ref<number | null>(null);
const fileInput = ref<HTMLInputElement | null>(null);
const confirmTarget = ref<UploadItem | null>(null);

const uploadMut = useMutation({
  mutationFn: (file: File) => uploadApi.upload(file, (p) => (progress.value = p)),
  onSuccess: () => {
    qc.invalidateQueries({ queryKey: ['uploads'] });
    toast.success(t('uploads.uploaded'));
  },
  onError: (err) => toast.error(t('common.somethingWrong'), apiErrorMessage(err)),
  onSettled: () => (progress.value = null),
});

const deleteMut = useMutation({
  mutationFn: (id: string) => uploadApi.remove(id),
  onSuccess: () => {
    qc.invalidateQueries({ queryKey: ['uploads'] });
    toast.success(t('uploads.deleted'));
  },
});

function handleFiles(files: FileList | null) {
  if (!files) return;
  Array.from(files).forEach((file) => uploadMut.mutate(file));
}

function onDrop(e: DragEvent) {
  dragging.value = false;
  handleFiles(e.dataTransfer?.files ?? null);
}

async function confirmDelete() {
  if (!confirmTarget.value) return;
  await deleteMut.mutateAsync(confirmTarget.value.id);
  confirmTarget.value = null;
}

function isImage(item: UploadItem) {
  return (item.content_type ?? '').startsWith('image/');
}
</script>

<template>
  <div>
    <PageHeader :title="t('uploads.title')" />

    <!-- Drop zone -->
    <div
      :class="[
        'mb-6 flex flex-col items-center justify-center rounded-lg border-2 border-dashed p-10 text-center transition-colors',
        dragging ? 'border-primary bg-primary/5' : 'border-border bg-card',
      ]"
      @dragover.prevent="dragging = true"
      @dragleave.prevent="dragging = false"
      @drop.prevent="onDrop"
      @click="fileInput?.click()"
    >
      <div class="flex h-14 w-14 items-center justify-center rounded-full bg-primary/15">
        <UploadCloud class="h-7 w-7 text-primary" />
      </div>
      <p class="mt-3 font-medium text-text-primary">{{ t('uploads.dropHere') }}</p>
      <p class="text-sm text-text-muted">{{ t('uploads.orBrowse') }}</p>
      <p class="mt-1 text-xs text-text-disabled">{{ t('uploads.supported') }}</p>
      <input
        ref="fileInput"
        type="file"
        multiple
        class="hidden"
        accept="image/*,.pdf"
        @change="handleFiles(($event.target as HTMLInputElement).files)"
      />
      <div v-if="progress !== null" class="mt-4 w-full max-w-xs">
        <Progress :value="progress" />
        <p class="mt-1 text-xs text-text-muted">{{ t('uploads.uploading') }} {{ progress }}%</p>
      </div>
    </div>

    <div v-if="isLoading" class="space-y-3">
      <Skeleton height="64px" /><Skeleton height="64px" />
    </div>
    <ErrorState v-else-if="isError" @retry="refetch()" />
    <EmptyState
      v-else-if="(data?.length ?? 0) === 0"
      :icon="FileText"
      :title="t('uploads.empty')"
      :description="t('uploads.emptyHint')"
    />

    <div v-else class="space-y-3">
      <Card v-for="item in data" :key="item.id" :padded="false" class="flex items-center gap-4 p-4">
        <div class="flex h-11 w-11 items-center justify-center rounded-md bg-surface text-text-muted">
          <component :is="isImage(item) ? ImageIcon : FileText" class="h-5 w-5" />
        </div>
        <div class="min-w-0 flex-1">
          <p class="truncate font-medium text-text-primary">{{ item.filename }}</p>
          <p class="text-xs text-text-muted">
            {{ formatFileSize(item.size) }} · {{ formatDateTime(item.created_at, locale) }}
          </p>
        </div>
        <Badge v-if="item.status" variant="info">{{ item.status }}</Badge>
        <button
          class="rounded-md p-2 text-text-muted hover:bg-critical/10 hover:text-critical"
          :aria-label="t('common.delete')"
          @click="confirmTarget = item"
        >
          <Trash2 class="h-4 w-4" />
        </button>
      </Card>
    </div>

    <ConfirmDialog
      :open="!!confirmTarget"
      :title="t('uploads.confirmDelete')"
      danger
      :loading="deleteMut.isPending.value"
      @confirm="confirmDelete"
      @cancel="confirmTarget = null"
    />
  </div>
</template>
