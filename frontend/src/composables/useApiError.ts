import type { ApiError } from '@/api/client';

export function isApiError(error: unknown): error is ApiError {
  return (
    typeof error === 'object' &&
    error !== null &&
    'code' in error &&
    'message' in error
  );
}

export function apiErrorMessage(error: unknown, fallback = 'Something went wrong'): string {
  if (isApiError(error)) return error.message || fallback;
  if (error instanceof Error) return error.message;
  return fallback;
}

// A 404/501 from an unimplemented endpoint should degrade gracefully.
export function isUnavailable(error: unknown): boolean {
  return isApiError(error) && (error.status === 404 || error.status === 501 || error.status === 405);
}
