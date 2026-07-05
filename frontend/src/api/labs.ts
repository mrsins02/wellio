import { deleteData, getData, postData } from './client';
import type {
  ImagingResult,
  LabResult,
  LabTimelinePoint,
  SymptomCreate,
  SymptomEntry,
} from '@/types/api';

export const labsApi = {
  list: () => getData<LabResult[]>('/labs'),
  get: (id: string) => getData<LabResult>(`/labs/${id}`),
  timeline: (marker: string) =>
    getData<LabTimelinePoint[]>('/labs/timeline', { params: { marker } }),
};

export const imagingApi = {
  list: () => getData<ImagingResult[]>('/imaging'),
  get: (id: string) => getData<ImagingResult>(`/imaging/${id}`),
};

export const symptomsApi = {
  list: () => getData<SymptomEntry[]>('/symptoms'),
  create: (payload: SymptomCreate) => postData<SymptomEntry>('/symptoms', payload),
  remove: (id: string) => deleteData(`/symptoms/${id}`),
};
