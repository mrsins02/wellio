import { getData, postData } from './client';
import type { NotificationPublic, UnreadCount } from '@/types/api';

export const notificationApi = {
  list: (unreadOnly = false) =>
    getData<NotificationPublic[]>('/notifications', { params: { unread_only: unreadOnly } }),
  unreadCount: () => getData<UnreadCount>('/notifications/unread-count'),
  markRead: (id: string) => postData<NotificationPublic>(`/notifications/${id}/read`),
  markAllRead: async () => {
    await postData('/notifications/read-all');
  },
};
