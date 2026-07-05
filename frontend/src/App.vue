<script setup lang="ts">
import { onErrorCaptured, ref } from 'vue';
import Toaster from '@/components/common/Toaster.vue';
import ErrorState from '@/components/common/ErrorState.vue';

// Global error boundary: catches render errors from any child route.
const boundaryError = ref<string | null>(null);

onErrorCaptured((err) => {
  boundaryError.value = err instanceof Error ? err.message : String(err);
  // eslint-disable-next-line no-console
  console.error('App boundary caught:', err);
  return false;
});

function reset() {
  boundaryError.value = null;
  window.location.reload();
}
</script>

<template>
  <div class="min-h-screen bg-bg text-text-primary">
    <ErrorState v-if="boundaryError" :message="boundaryError" @retry="reset" />
    <RouterView v-else />
    <Toaster />
  </div>
</template>
