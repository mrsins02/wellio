import { createApp } from 'vue';
import { createPinia } from 'pinia';
import { VueQueryPlugin } from '@tanstack/vue-query';
import App from './App.vue';
import { router } from './router';
import { i18n } from './locales';
import { queryClient } from './api/queryClient';
import { wireAuthBridge } from './stores/auth';
import { useUiStore } from './stores/ui';
import './styles/main.css';

const app = createApp(App);
const pinia = createPinia();

app.use(pinia);

// Wire axios <-> auth store and initialize language/direction before mount.
wireAuthBridge();
useUiStore().initLanguage();

app.use(router);
app.use(i18n);
app.use(VueQueryPlugin, { queryClient });

app.mount('#app');
