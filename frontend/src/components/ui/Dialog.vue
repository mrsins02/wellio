<script setup lang="ts">
import { X } from 'lucide-vue-next';

defineProps<{ open: boolean; title?: string }>();
const emit = defineEmits<{ close: [] }>();
</script>

<template>
  <Teleport to="body">
    <Transition name="fade">
      <div
        v-if="open"
        class="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4"
        @click.self="emit('close')"
      >
        <div
          class="animate-fade-in w-full max-w-lg rounded-lg border border-border bg-card-elevated shadow-dialog"
          role="dialog"
          aria-modal="true"
        >
          <div class="flex items-center justify-between border-b border-divider px-5 py-4">
            <h3 class="text-lg font-semibold text-text-primary">{{ title }}</h3>
            <button
              class="rounded-md p-1 text-text-muted hover:bg-surface hover:text-text-primary"
              :aria-label="'Close'"
              @click="emit('close')"
            >
              <X class="h-5 w-5" />
            </button>
          </div>
          <div class="max-h-[70vh] overflow-y-auto p-5">
            <slot />
          </div>
          <div v-if="$slots.footer" class="flex justify-end gap-2 border-t border-divider px-5 py-4">
            <slot name="footer" />
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
