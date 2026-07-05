import { QueryClient } from '@tanstack/vue-query';
import { isUnavailable } from '@/composables/useApiError';

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30_000,
      retry: (failureCount, error) => {
        // Do not retry gracefully-degraded (missing) endpoints.
        if (isUnavailable(error)) return false;
        return failureCount < 2;
      },
      refetchOnWindowFocus: false,
    },
  },
});
