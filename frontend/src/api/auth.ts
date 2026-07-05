import { postData, rawClient } from './client';
import type {
  DataResponse,
  LoginRequest,
  RegisterRequest,
  TokenPair,
  UserPublic,
} from '@/types/api';

export const authApi = {
  async register(payload: RegisterRequest): Promise<UserPublic> {
    return postData<UserPublic>('/auth/register', payload);
  },
  async login(payload: LoginRequest): Promise<TokenPair> {
    return postData<TokenPair>('/auth/login', payload);
  },
  async logout(refreshToken: string): Promise<void> {
    await rawClient.post('/auth/logout', { refresh_token: refreshToken });
  },
  async me(): Promise<UserPublic> {
    const { data } = await rawClient.get<DataResponse<UserPublic>>('/auth/me');
    return data.data;
  },
};
