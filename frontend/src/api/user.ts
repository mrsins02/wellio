import { deleteData, getData, patchData } from './client';
import type {
  UserPublic,
  UserSettingsPublic,
  UserSettingsUpdate,
  UserUpdate,
} from '@/types/api';

export const userApi = {
  getMe: () => getData<UserPublic>('/users/me'),
  updateMe: (payload: UserUpdate) => patchData<UserPublic>('/users/me', payload),
  deleteMe: () => deleteData('/users/me'),
  getSettings: () => getData<UserSettingsPublic>('/users/settings'),
  updateSettings: (payload: UserSettingsUpdate) =>
    patchData<UserSettingsPublic>('/users/settings', payload),
};
