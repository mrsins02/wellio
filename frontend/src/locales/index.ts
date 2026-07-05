import { createI18n } from 'vue-i18n';
import en from './en';
import fa from './fa';

const stored = (localStorage.getItem('wellio.lang') as 'en' | 'fa' | null) ?? 'en';

export const i18n = createI18n({
  legacy: false,
  locale: stored,
  fallbackLocale: 'en',
  messages: { en, fa },
});

export type MessageSchema = typeof en;
