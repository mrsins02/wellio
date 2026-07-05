import { defineStore } from 'pinia';
import { authApi } from '@/api/auth';
import { registerTokenBridge } from '@/api/client';
import type { LoginRequest, RegisterRequest, TokenPair, UserPublic } from '@/types/api';

const ACCESS_KEY = 'wellio.access_token';
const REFRESH_KEY = 'wellio.refresh_token';

// NOTE: The spec prefers storing the refresh token in a secure HttpOnly cookie.
// The backend does not expose a cookie-based flow yet, so for this build we
// persist tokens to localStorage. Swap to cookies once the backend supports it.

interface AuthState {
  accessToken: string | null;
  refreshToken: string | null;
  user: UserPublic | null;
  initialized: boolean;
}

export const useAuthStore = defineStore('auth', {
  state: (): AuthState => ({
    accessToken: localStorage.getItem(ACCESS_KEY),
    refreshToken: localStorage.getItem(REFRESH_KEY),
    user: null,
    initialized: false,
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.accessToken),
  },
  actions: {
    setTokens(tokens: TokenPair) {
      this.accessToken = tokens.access_token;
      this.refreshToken = tokens.refresh_token;
      localStorage.setItem(ACCESS_KEY, tokens.access_token);
      localStorage.setItem(REFRESH_KEY, tokens.refresh_token);
    },
    clear() {
      this.accessToken = null;
      this.refreshToken = null;
      this.user = null;
      localStorage.removeItem(ACCESS_KEY);
      localStorage.removeItem(REFRESH_KEY);
    },
    async login(payload: LoginRequest) {
      const tokens = await authApi.login(payload);
      this.setTokens(tokens);
      await this.fetchMe();
    },
    async register(payload: RegisterRequest) {
      await authApi.register(payload);
      await this.login({ username: payload.username, password: payload.password });
    },
    async fetchMe() {
      this.user = await authApi.me();
      return this.user;
    },
    async bootstrap() {
      if (this.accessToken && !this.user) {
        try {
          await this.fetchMe();
        } catch {
          this.clear();
        }
      }
      this.initialized = true;
    },
    async logout() {
      const token = this.refreshToken;
      this.clear();
      if (token) {
        try {
          await authApi.logout(token);
        } catch {
          // best-effort; state already cleared
        }
      }
    },
  },
});

// Wire the axios bridge so the interceptor can read/refresh tokens without
// importing the store (avoids a circular dependency).
export function wireAuthBridge(): void {
  const store = useAuthStore();
  registerTokenBridge({
    getAccessToken: () => store.accessToken,
    getRefreshToken: () => store.refreshToken,
    setTokens: (tokens) => store.setTokens(tokens),
    onAuthFailure: () => {
      store.clear();
      if (window.location.pathname !== '/login') {
        window.location.assign('/login');
      }
    },
  });
}
