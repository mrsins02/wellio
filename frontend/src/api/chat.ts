import { deleteData, getData, postData } from './client';
import type { ChatMessage, Conversation } from '@/types/api';

export const chatApi = {
  list: () => getData<Conversation[]>('/chat'),
  create: (title?: string) => postData<Conversation>('/chat', { title }),
  get: (id: string) => getData<Conversation>(`/chat/${id}`),
  sendMessage: (id: string, content: string) =>
    postData<ChatMessage>(`/chat/${id}/messages`, { content }),
  remove: (id: string) => deleteData(`/chat/${id}`),
};
