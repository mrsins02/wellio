import { deleteData, getData, patchData, postData } from './client';
import type {
  CalendarEventCreate,
  CalendarEventPublic,
  CalendarItemPublic,
  OccurrencePublic,
  ReminderCreate,
  ReminderPublic,
  ReminderUpdate,
} from '@/types/api';

export const reminderApi = {
  list: (activeOnly = false) =>
    getData<ReminderPublic[]>('/reminders', { params: { active_only: activeOnly } }),
  get: (id: string) => getData<ReminderPublic>(`/reminders/${id}`),
  create: (payload: ReminderCreate) => postData<ReminderPublic>('/reminders', payload),
  update: (id: string, payload: ReminderUpdate) =>
    patchData<ReminderPublic>(`/reminders/${id}`, payload),
  remove: (id: string) => deleteData(`/reminders/${id}`),
  occurrences: (id: string, count = 10) =>
    getData<string[]>(`/reminders/${id}/occurrences`, { params: { count } }),
  complete: (id: string, scheduledFor: string) =>
    postData<OccurrencePublic>(`/reminders/${id}/complete`, { scheduled_for: scheduledFor }),
};

export const calendarApi = {
  window: (start: string, end: string) =>
    getData<CalendarItemPublic[]>('/calendar', { params: { start, end } }),
  addEvent: (payload: CalendarEventCreate) =>
    postData<CalendarEventPublic>('/calendar/events', payload),
  deleteEvent: (id: string) => deleteData(`/calendar/events/${id}`),
};
