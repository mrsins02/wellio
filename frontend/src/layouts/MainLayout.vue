<script setup lang="ts">
import Sidebar from '@/components/layout/Sidebar.vue';
import Topbar from '@/components/layout/Topbar.vue';
import { useUiStore } from '@/stores/ui';

const ui = useUiStore();
</script>

<template>
  <div class="flex h-screen overflow-hidden bg-bg">
    <!-- Desktop sidebar -->
    <div class="hidden lg:block">
      <Sidebar />
    </div>

    <!-- Mobile drawer -->
    <Transition name="drawer">
      <div v-if="ui.sidebarOpen" class="fixed inset-0 z-50 lg:hidden">
        <div class="absolute inset-0 bg-black/60" @click="ui.closeSidebar()" />
        <div class="relative h-full"><Sidebar /></div>
      </div>
    </Transition>

    <div class="flex flex-1 flex-col overflow-hidden">
      <Topbar />
      <main class="flex-1 overflow-y-auto">
        <div class="mx-auto w-full max-w-[1600px] p-4 md:p-6 lg:p-8">
          <RouterView v-slot="{ Component }">
            <component :is="Component" class="animate-fade-in" />
          </RouterView>
        </div>
      </main>
    </div>
  </div>
</template>

<style scoped>
.drawer-enter-active,
.drawer-leave-active {
  transition: opacity 0.2s ease;
}
.drawer-enter-from,
.drawer-leave-to {
  opacity: 0;
}
</style>
