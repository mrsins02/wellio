import { getData, patchData, postData } from './client';
import type { HealthPassportPublic, HealthPassportUpdate } from '@/types/api';

export const passportApi = {
  get: () => getData<HealthPassportPublic>('/health/passport'),
  update: (payload: HealthPassportUpdate) =>
    patchData<HealthPassportPublic>('/health/passport', payload),
  initialize: (updates: HealthPassportUpdate, complete = false) =>
    postData<HealthPassportPublic>('/health/initialize', { updates, complete }),
};
