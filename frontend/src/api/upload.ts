import { deleteData, getData, rawClient } from './client';
import type { DataResponse, UploadItem } from '@/types/api';

export const uploadApi = {
  list: () => getData<UploadItem[]>('/uploads'),
  get: (id: string) => getData<UploadItem>(`/uploads/${id}`),
  remove: (id: string) => deleteData(`/uploads/${id}`),
  upload: async (file: File, onProgress?: (pct: number) => void): Promise<UploadItem> => {
    const form = new FormData();
    form.append('file', file);
    const { data } = await rawClient.post<DataResponse<UploadItem>>('/uploads', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: (e) => {
        if (onProgress && e.total) {
          onProgress(Math.round((e.loaded / e.total) * 100));
        }
      },
    });
    return data.data;
  },
};
