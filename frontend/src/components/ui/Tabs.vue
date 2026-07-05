<script setup lang="ts">
defineProps<{
  modelValue: string;
  tabs: { value: string; label: string }[];
}>();
defineEmits<{ 'update:modelValue': [value: string] }>();
</script>

<template>
  <div class="flex gap-1 border-b border-divider" role="tablist">
    <button
      v-for="tab in tabs"
      :key="tab.value"
      role="tab"
      :aria-selected="modelValue === tab.value"
      :class="[
        '-mb-px border-b-2 px-4 py-2.5 text-sm font-medium transition-colors',
        modelValue === tab.value
          ? 'border-primary text-primary'
          : 'border-transparent text-text-muted hover:text-text-secondary',
      ]"
      @click="$emit('update:modelValue', tab.value)"
    >
      {{ tab.label }}
    </button>
  </div>
</template>
