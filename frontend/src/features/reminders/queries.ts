import { useMutation, useQuery, useQueryClient } from '@tanstack/vue-query';
import { reminderApi } from '@/api/reminder';
import type { ReminderCreate, ReminderUpdate } from '@/types/api';

export function useReminders(activeOnly = false) {
  return useQuery({
    queryKey: ['reminders', { activeOnly }],
    queryFn: () => reminderApi.list(activeOnly),
  });
}

export function useCreateReminder() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (payload: ReminderCreate) => reminderApi.create(payload),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['reminders'] }),
  });
}

export function useUpdateReminder() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, payload }: { id: string; payload: ReminderUpdate }) =>
      reminderApi.update(id, payload),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['reminders'] }),
  });
}

export function useDeleteReminder() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => reminderApi.remove(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['reminders'] }),
  });
}
