<script setup lang="ts">
withDefaults(defineProps<{ size?: number; showText?: boolean }>(), {
  size: 32,
  showText: true,
});
</script>

<template>
  <div class="flex items-center gap-2.5">
    <svg :width="size" :height="size" viewBox="0 0 32 32" fill="none" aria-hidden="true">
      <rect width="32" height="32" rx="9" fill="url(#wellio-grad)" />
      <path
        d="M5 17h4.5l1.8-5.5L15 22l2.7-8 1.6 3H27"
        stroke="#fff"
        stroke-width="2.3"
        stroke-linecap="round"
        stroke-linejoin="round"
      />
      <defs>
        <linearGradient id="wellio-grad" x1="0" y1="0" x2="32" y2="32">
          <stop stop-color="#3B82F6" />
          <stop offset="1" stop-color="#14B8A6" />
        </linearGradient>
      </defs>
    </svg>
    <span v-if="showText" class="text-lg font-bold tracking-tight text-text-primary">Wellio</span>
  </div>
</template>
