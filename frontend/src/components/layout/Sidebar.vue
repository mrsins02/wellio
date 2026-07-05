<script setup lang="ts">
import {
  LayoutDashboard,
  MessageSquare,
  HeartPulse,
  Clock,
  Upload,
  BellRing,
  Calendar,
  FileText,
  Stethoscope,
  User,
  Settings,
  LogOut,
} from 'lucide-vue-next';
import { useRouter } from 'vue-router';
import { useI18n } from 'vue-i18n';
import Logo from '@/components/common/Logo.vue';
import { useAuthStore } from '@/stores/auth';
import { useUiStore } from '@/stores/ui';

const { t } = useI18n();
const router = useRouter();
const auth = useAuthStore();
const ui = useUiStore();

const links = [
  { to: '/dashboard', icon: LayoutDashboard, key: 'dashboard' },
  { to: '/chat', icon: MessageSquare, key: 'chat' },
  { to: '/passport', icon: HeartPulse, key: 'passport' },
  { to: '/timeline', icon: Clock, key: 'timeline' },
  { to: '/uploads', icon: Upload, key: 'uploads' },
  { to: '/reminders', icon: BellRing, key: 'reminders' },
  { to: '/calendar', icon: Calendar, key: 'calendar' },
  { to: '/doctor-report', icon: FileText, key: 'doctorReport' },
  { to: '/appointments', icon: Stethoscope, key: 'appointments' },
  { to: '/profile', icon: User, key: 'profile' },
  { to: '/settings', icon: Settings, key: 'settings' },
] as const;

async function logout() {
  await auth.logout();
  router.push('/login');
}
</script>

<template>
  <aside class="flex h-full w-64 flex-col border-e border-border bg-bg-secondary">
    <div class="flex h-16 items-center px-5">
      <Logo />
    </div>
    <nav class="flex-1 space-y-1 overflow-y-auto px-3 py-2">
      <RouterLink
        v-for="link in links"
        :key="link.to"
        :to="link.to"
        class="flex items-center gap-3 rounded-md px-3 py-2.5 text-sm font-medium text-text-secondary transition-colors hover:bg-surface hover:text-text-primary"
        active-class="!bg-primary/15 !text-primary"
        @click="ui.closeSidebar()"
      >
        <component :is="link.icon" class="h-5 w-5" />
        {{ t(`nav.${link.key}`) }}
      </RouterLink>
    </nav>
    <div class="border-t border-border p-3">
      <button
        class="flex w-full items-center gap-3 rounded-md px-3 py-2.5 text-sm font-medium text-text-secondary transition-colors hover:bg-critical/10 hover:text-critical"
        @click="logout"
      >
        <LogOut class="h-5 w-5" />
        {{ t('nav.logout') }}
      </button>
    </div>
  </aside>
</template>
