import { getData } from './client';
import type { ChartData, DashboardSummary, TimelineEvent } from '@/types/api';

export const dashboardApi = {
  summary: () => getData<DashboardSummary>('/dashboard'),
  timeline: () => getData<TimelineEvent[]>('/dashboard/timeline'),
  charts: (marker: string, range: string) =>
    getData<ChartData>('/dashboard/charts', { params: { marker, range } }),
};
