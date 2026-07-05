import { useQuery } from '@tanstack/vue-query';
import { type Ref } from 'vue';
import { dashboardApi } from '@/api/dashboard';

export function useDashboardSummary() {
  return useQuery({
    queryKey: ['dashboard', 'summary'],
    queryFn: () => dashboardApi.summary(),
  });
}

export function useDashboardTimeline() {
  return useQuery({
    queryKey: ['dashboard', 'timeline'],
    queryFn: () => dashboardApi.timeline(),
  });
}

export function useDashboardChart(marker: Ref<string>, range: Ref<string>) {
  return useQuery({
    queryKey: ['dashboard', 'charts', marker, range],
    queryFn: () => dashboardApi.charts(marker.value, range.value),
  });
}
