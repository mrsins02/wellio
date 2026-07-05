import { defineStore } from 'pinia';
import type { Language } from '@/types/api';

const LANG_KEY = 'wellio.lang';

function applyDirection(lang: Language): void {
  const dir = lang === 'fa' ? 'rtl' : 'ltr';
  document.documentElement.setAttribute('dir', dir);
  document.documentElement.setAttribute('lang', lang);
}

export const useUiStore = defineStore('ui', {
  state: () => ({
    sidebarOpen: false,
    language: (localStorage.getItem(LANG_KEY) as Language | null) ?? 'en',
  }),
  actions: {
    toggleSidebar() {
      this.sidebarOpen = !this.sidebarOpen;
    },
    closeSidebar() {
      this.sidebarOpen = false;
    },
    setLanguage(lang: Language) {
      this.language = lang;
      localStorage.setItem(LANG_KEY, lang);
      applyDirection(lang);
    },
    initLanguage() {
      applyDirection(this.language);
    },
  },
});
