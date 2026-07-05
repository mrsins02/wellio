import axios, {
  type AxiosError,
  type AxiosInstance,
  type AxiosRequestConfig,
  type InternalAxiosRequestConfig,
} from 'axios';
import type { DataResponse, ErrorResponse, TokenPair } from '@/types/api';

const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8080';

export interface ApiError {
  code: string;
  message: string;
  details: Record<string, unknown>;
  status?: number;
}

// Token accessors are wired by the auth store to avoid a circular import.
interface TokenBridge {
  getAccessToken: () => string | null;
  getRefreshToken: () => string | null;
  setTokens: (tokens: TokenPair) => void;
  onAuthFailure: () => void;
}

let bridge: TokenBridge = {
  getAccessToken: () => null,
  getRefreshToken: () => null,
  setTokens: () => undefined,
  onAuthFailure: () => undefined,
};

export function registerTokenBridge(next: TokenBridge): void {
  bridge = next;
}

export const rawClient: AxiosInstance = axios.create({
  baseURL: `${BASE_URL}/api/v1`,
  headers: { 'Content-Type': 'application/json' },
  timeout: 30000,
});

// Separate client for the root-level system probes (/health, /ready) and refresh.
export const systemClient: AxiosInstance = axios.create({
  baseURL: BASE_URL,
  timeout: 10000,
});

rawClient.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = bridge.getAccessToken();
  if (token) {
    config.headers.set('Authorization', `Bearer ${token}`);
  }
  return config;
});

// ---- Single-flight refresh ----
let refreshing: Promise<TokenPair | null> | null = null;

async function performRefresh(): Promise<TokenPair | null> {
  const refreshToken = bridge.getRefreshToken();
  if (!refreshToken) return null;
  try {
    const { data } = await rawClient.post<DataResponse<TokenPair>>(
      '/auth/refresh',
      { refresh_token: refreshToken },
      { headers: { 'X-Skip-Auth-Retry': 'true' } },
    );
    bridge.setTokens(data.data);
    return data.data;
  } catch {
    return null;
  }
}

rawClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError<ErrorResponse>) => {
    const original = error.config as (AxiosRequestConfig & { _retried?: boolean }) | undefined;
    const status = error.response?.status;

    const isRefreshCall = original?.url?.includes('/auth/refresh');
    const skipRetry = original?.headers?.['X-Skip-Auth-Retry'];

    if (status === 401 && original && !original._retried && !isRefreshCall && !skipRetry) {
      original._retried = true;
      if (!refreshing) {
        refreshing = performRefresh().finally(() => {
          refreshing = null;
        });
      }
      const tokens = await refreshing;
      if (tokens) {
        original.headers = original.headers ?? {};
        (original.headers as Record<string, string>)['Authorization'] =
          `Bearer ${tokens.access_token}`;
        return rawClient(original);
      }
      bridge.onAuthFailure();
    }

    return Promise.reject(normalizeError(error));
  },
);

export function normalizeError(error: unknown): ApiError {
  if (axios.isAxiosError(error)) {
    const axErr = error as AxiosError<ErrorResponse>;
    const payload = axErr.response?.data;
    if (payload && payload.success === false && payload.error) {
      return { ...payload.error, status: axErr.response?.status };
    }
    return {
      code: axErr.code ?? 'network_error',
      message: axErr.message || 'A network error occurred.',
      details: {},
      status: axErr.response?.status,
    };
  }
  return {
    code: 'unknown_error',
    message: error instanceof Error ? error.message : 'An unexpected error occurred.',
    details: {},
  };
}

// Convenience unwrappers for typed responses.
export async function getData<T>(url: string, config?: AxiosRequestConfig): Promise<T> {
  const { data } = await rawClient.get<DataResponse<T>>(url, config);
  return data.data;
}

export async function postData<T>(
  url: string,
  body?: unknown,
  config?: AxiosRequestConfig,
): Promise<T> {
  const { data } = await rawClient.post<DataResponse<T>>(url, body, config);
  return data.data;
}

export async function patchData<T>(url: string, body?: unknown): Promise<T> {
  const { data } = await rawClient.patch<DataResponse<T>>(url, body);
  return data.data;
}

export async function deleteData(url: string): Promise<void> {
  await rawClient.delete(url);
}
