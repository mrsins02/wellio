<script setup lang="ts">
import type { Component } from 'vue';
import { Inbox } from 'lucide-vue-next';

withDefaults(
  defineProps<{ icon?: Component; title: string; description?: string }>(),
  { icon: Inbox },
);
</script>

<template>
  <div class="flex flex-col items-center justify-center gap-3 px-6 py-14 text-center">
    <div class="flex h-14 w-14 items-center justify-center rounded-full bg-surface">
      <component :is="icon" class="h-7 w-7 text-text-muted" />
    </div>
    <h3 class="text-base font-semibold text-text-primary">{{ title }}</h3>
    <p v-if="description" class="max-w-sm text-sm text-text-muted">{{ description }}</p>
    <div v-if="$slots.action" class="mt-2"><slot name="action" /></div>
  </div>
</template>
