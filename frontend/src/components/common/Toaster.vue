<script setup lang="ts">
import { CheckCircle2, XCircle, Info, AlertTriangle, X } from 'lucide-vue-next';
import { useToastStore } from '@/stores/toast';
import type { ToastVariant } from '@/stores/toast';

const store = useToastStore();

const icons = {
  success: CheckCircle2,
  error: XCircle,
  info: Info,
  warning: AlertTriangle,
};
const accent: Record<ToastVariant, string> = {
  success: 'border-l-accent',
  error: 'border-l-critical',
  info: 'border-l-info',
  warning: 'border-l-warning',
};
const iconColor: Record<ToastVariant, string> = {
  success: 'text-accent',
  error: 'text-critical',
  info: 'text-info',
  warning: 'text-warning',
};
</script>

<template>
  <div class="fixed bottom-4 end-4 z-[100] flex w-[calc(100vw-2rem)] max-w-sm flex-col gap-2">
    <TransitionGroup name="toast">
      <div
        v-for="toast in store.toasts"
        :key="toast.id"
        :class="[
          'animate-fade-in flex items-start gap-3 rounded-md border border-border border-l-4 bg-card-elevated p-4 shadow-float',
          accent[toast.variant],
        ]"
        role="status"
      >
        <component :is="icons[toast.variant]" :class="['mt-0.5 h-5 w-5 shrink-0', iconColor[toast.variant]]" />
        <div class="flex-1">
          <p class="text-sm font-semibold text-text-primary">{{ toast.title }}</p>
          <p v-if="toast.message" class="mt-0.5 text-xs text-text-muted">{{ toast.message }}</p>
        </div>
        <button class="text-text-muted hover:text-text-primary" aria-label="Dismiss" @click="store.dismiss(toast.id)">
          <X class="h-4 w-4" />
        </button>
      </div>
    </TransitionGroup>
  </div>
</template>

<style scoped>
.toast-enter-active,
.toast-leave-active {
  transition: all 0.25s ease;
}
.toast-enter-from,
.toast-leave-to {
  opacity: 0;
  transform: translateX(1rem);
}
</style>
