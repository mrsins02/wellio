<script setup lang="ts">
import { Loader2 } from 'lucide-vue-next';
withDefaults(defineProps<{ size?: number }>(), { size: 20 });
</script>

<template>
  <Loader2 class="animate-spin text-primary" :style="{ width: `${size}px`, height: `${size}px` }" />
</template>
