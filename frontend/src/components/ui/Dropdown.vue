<script setup lang="ts">
import { ref, onBeforeUnmount, onMounted } from 'vue';

const open = ref(false);
const root = ref<HTMLElement | null>(null);

function toggle() {
  open.value = !open.value;
}
function close() {
  open.value = false;
}
function onClickOutside(e: MouseEvent) {
  if (root.value && !root.value.contains(e.target as Node)) close();
}
onMounted(() => document.addEventListener('click', onClickOutside));
onBeforeUnmount(() => document.removeEventListener('click', onClickOutside));

defineExpose({ close });
</script>

<template>
  <div ref="root" class="relative">
    <div @click="toggle">
      <slot name="trigger" :open="open" />
    </div>
    <Transition name="dropdown">
      <div
        v-if="open"
        class="absolute end-0 z-40 mt-2 min-w-[200px] rounded-md border border-border bg-card-elevated p-1 shadow-float"
        @click="close"
      >
        <slot name="content" />
      </div>
    </Transition>
  </div>
</template>

<style scoped>
.dropdown-enter-active,
.dropdown-leave-active {
  transition: opacity 0.15s ease, transform 0.15s ease;
}
.dropdown-enter-from,
.dropdown-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}
</style>
