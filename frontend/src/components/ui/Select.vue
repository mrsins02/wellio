<script setup lang="ts">
defineProps<{
  modelValue?: string | number | null;
  label?: string;
  error?: string;
  disabled?: boolean;
  id?: string;
  options: { value: string | number; label: string }[];
  placeholder?: string;
}>();

defineEmits<{ 'update:modelValue': [value: string] }>();
</script>

<template>
  <div class="flex flex-col gap-1.5">
    <label v-if="label" :for="id" class="text-sm font-medium text-text-secondary">{{ label }}</label>
    <select
      :id="id"
      :value="modelValue ?? ''"
      :disabled="disabled"
      :class="[
        'h-11 rounded-md border bg-surface px-3 text-sm text-text-primary',
        'transition-colors focus:border-primary disabled:opacity-50',
        error ? 'border-critical' : 'border-border',
      ]"
      @change="$emit('update:modelValue', ($event.target as HTMLSelectElement).value)"
    >
      <option v-if="placeholder" value="" disabled>{{ placeholder }}</option>
      <option v-for="opt in options" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
    </select>
    <p v-if="error" class="text-xs text-critical">{{ error }}</p>
  </div>
</template>
