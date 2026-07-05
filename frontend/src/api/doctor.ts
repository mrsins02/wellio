import { getData, postData } from './client';
import type { DoctorHistoryItem, DoctorReport } from '@/types/api';

export const doctorApi = {
  report: () => getData<DoctorReport>('/doctor/report'),
  history: () => getData<DoctorHistoryItem[]>('/doctor/history'),
  prescription: (payload: Record<string, unknown>) =>
    postData<Record<string, unknown>>('/doctor/prescription', payload),
};
