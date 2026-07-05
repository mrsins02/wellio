<script setup lang="ts">
import { Menu, Search, LogOut, User, Settings } from 'lucide-vue-next';
import { useRouter } from 'vue-router';
import { useI18n } from 'vue-i18n';
import Avatar from '@/components/ui/Avatar.vue';
import Dropdown from '@/components/ui/Dropdown.vue';
import LanguageSwitcher from './LanguageSwitcher.vue';
import NotificationBell from './NotificationBell.vue';
import { useAuthStore } from '@/stores/auth';
import { useUiStore } from '@/stores/ui';

const { t } = useI18n();
const router = useRouter();
const auth = useAuthStore();
const ui = useUiStore();

async function logout() {
  await auth.logout();
  router.push('/login');
}
</script>

<template>
  <header
    class="sticky top-0 z-30 flex h-16 items-center gap-3 border-b border-border bg-bg/80 px-4 backdrop-blur"
  >
    <button
      class="flex h-9 w-9 items-center justify-center rounded-md text-text-secondary hover:bg-surface lg:hidden"
      aria-label="Toggle menu"
      @click="ui.toggleSidebar()"
    >
      <Menu class="h-5 w-5" />
    </button>

    <div class="relative hidden max-w-md flex-1 md:block">
      <Search
        class="pointer-events-none absolute start-3 top-1/2 h-4 w-4 -translate-y-1/2 text-text-muted"
      />
      <input
        type="search"
        :placeholder="t('common.search')"
        class="h-9 w-full rounded-md border border-border bg-surface ps-9 pe-3 text-sm text-text-primary placeholder:text-text-disabled focus:border-primary"
      />
    </div>

    <div class="ms-auto flex items-center gap-2">
      <LanguageSwitcher />
      <NotificationBell />
      <Dropdown>
        <template #trigger>
          <button class="rounded-full" aria-label="Profile menu">
            <Avatar :name="auth.user?.full_name" size="sm" />
          </button>
        </template>
        <template #content>
          <div class="border-b border-divider px-3 py-2">
            <p class="truncate text-sm font-medium text-text-primary">
              {{ auth.user?.full_name }}
            </p>
            <p class="truncate text-xs text-text-muted">@{{ auth.user?.username }}</p>
          </div>
          <button
            class="flex w-full items-center gap-2 rounded px-3 py-2 text-sm text-text-secondary hover:bg-surface"
            @click="router.push('/profile')"
          >
            <User class="h-4 w-4" />{{ t('nav.profile') }}
          </button>
          <button
            class="flex w-full items-center gap-2 rounded px-3 py-2 text-sm text-text-secondary hover:bg-surface"
            @click="router.push('/settings')"
          >
            <Settings class="h-4 w-4" />{{ t('nav.settings') }}
          </button>
          <button
            class="flex w-full items-center gap-2 rounded px-3 py-2 text-sm text-critical hover:bg-critical/10"
            @click="logout"
          >
            <LogOut class="h-4 w-4" />{{ t('nav.logout') }}
          </button>
        </template>
      </Dropdown>
    </div>
  </header>
</template>
