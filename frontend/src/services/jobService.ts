import { api } from './api';
import { Job } from '../types';

export interface JobFilterParams {
  q?: string;
  location?: string;
  employment_type?: string;
  min_salary?: number;
  max_experience?: number;
  remote_only?: boolean;
  mine?: boolean;
  include_inactive?: boolean;
}

export const jobService = {
  list: (params?: JobFilterParams) => api.get<Job[]>('/jobs', { params }).then((r) => r.data),
  saved: () => api.get<Job[]>('/jobs/saved').then((r) => r.data),
  get: (id: number) => api.get<Job>(`/jobs/${id}`).then((r) => r.data),
  create: (payload: Record<string, unknown>) => api.post<Job>('/jobs', payload).then((r) => r.data),
  update: (id: number, payload: Record<string, unknown>) =>
    api.put<Job>(`/jobs/${id}`, payload).then((r) => r.data),
  remove: (id: number) => api.delete(`/jobs/${id}`).then((r) => r.data),
  toggleSave: (id: number) => api.post<{ message: string }>(`/jobs/${id}/save`).then((r) => r.data),
};
