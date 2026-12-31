import { api } from './api';
import { TokenResponse, User } from '../types';

export const authService = {
  register: (payload: {
    email: string;
    password: string;
    full_name: string;
    role: 'candidate' | 'recruiter';
    company_name?: string;
    company_website?: string;
  }) => api.post<TokenResponse>('/auth/register', payload).then((r) => r.data),

  login: (payload: { email: string; password: string }) =>
    api.post<TokenResponse>('/auth/login', payload).then((r) => r.data),

  refresh: () => api.post<TokenResponse>('/auth/refresh').then((r) => r.data),

  logout: () => api.post('/auth/logout').then((r) => r.data),

  me: () => api.get<User>('/auth/me').then((r) => r.data),

  forgotPassword: (email: string) =>
    api
      .post<{ message: string; dev_reset_token?: string | null }>('/auth/forgot-password', { email })
      .then((r) => r.data),

  resetPassword: (token: string, new_password: string) =>
    api.post<{ message: string }>('/auth/reset-password', { token, new_password }).then((r) => r.data),

  updateProfile: (payload: Record<string, unknown>) =>
    api.put<User>('/users/profile', payload).then((r) => r.data),
};
