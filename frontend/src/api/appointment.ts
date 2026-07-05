import { getData } from './client';
import type { Physician, Specialty } from '@/types/api';

export const appointmentApi = {
  specialties: () => getData<Specialty[]>('/appointments/specialties'),
  search: (specialty: string, city: string) =>
    getData<Physician[]>('/appointments/search', { params: { specialty, city } }),
};
