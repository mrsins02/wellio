import { defineStore } from 'pinia';

export type ToastVariant = 'success' | 'error' | 'info' | 'warning';

export interface Toast {
  id: number;
  title: string;
  message?: string;
  variant: ToastVariant;
  timeout: number;
}

let counter = 0;

export const useToastStore = defineStore('toast', {
  state: () => ({
    toasts: [] as Toast[],
  }),
  actions: {
    push(variant: ToastVariant, title: string, message?: string, timeout = 4500) {
      const id = ++counter;
      this.toasts.push({ id, variant, title, message, timeout });
      if (timeout > 0) {
        window.setTimeout(() => this.dismiss(id), timeout);
      }
      return id;
    },
    success(title: string, message?: string) {
      return this.push('success', title, message);
    },
    error(title: string, message?: string) {
      return this.push('error', title, message);
    },
    info(title: string, message?: string) {
      return this.push('info', title, message);
    },
    warning(title: string, message?: string) {
      return this.push('warning', title, message);
    },
    dismiss(id: number) {
      this.toasts = this.toasts.filter((t) => t.id !== id);
    },
  },
});
