import type { Priority } from '@/types/api';

export function priorityVariant(
  p: Priority,
): 'normal' | 'success' | 'warning' | 'critical' | 'info' | 'inactive' {
  switch (p) {
    case 'urgent':
      return 'critical';
    case 'high':
      return 'warning';
    case 'medium':
      return 'normal';
    default:
      return 'inactive';
  }
}
