import { api } from './api';
import {
  ActivityLogItem,
  AdminDashboard,
  Application,
  CandidateDashboard,
  Job,
  JobMatch,
  NotificationItem,
  RecruiterDashboard,
  User,
} from '../types';

export const matchingService = {
  analyze: (resume_id?: number, job_id?: number) =>
    api.post<JobMatch[]>('/matching/analyze', { resume_id, job_id }).then((r) => r.data),
  recommendations: (params?: {
    resume_id?: number;
    location?: string;
    employment_type?: string;
    min_salary?: number;
    max_experience?: number;
    min_score?: number;
  }) => api.get<JobMatch[]>('/matching/recommendations', { params }).then((r) => r.data),
  forJob: (jobId: number, resumeId?: number) =>
    api
      .get<JobMatch>(`/matching/${jobId}`, { params: resumeId ? { resume_id: resumeId } : undefined })
      .then((r) => r.data),
};

export const applicationService = {
  apply: (payload: { job_id: number; resume_id?: number; cover_letter?: string }) =>
    api.post<Application>('/applications', payload).then((r) => r.data),
  list: (params?: { job_id?: number; status?: string }) =>
    api.get<Application[]>('/applications', { params }).then((r) => r.data),
  updateStatus: (id: number, status: string, recruiter_notes?: string) =>
    api.put<Application>(`/applications/${id}/status`, { status, recruiter_notes }).then((r) => r.data),
};

export const dashboardService = {
  candidate: () => api.get<CandidateDashboard>('/dashboard/candidate').then((r) => r.data),
  recruiter: () => api.get<RecruiterDashboard>('/dashboard/recruiter').then((r) => r.data),
  admin: () => api.get<AdminDashboard>('/dashboard/admin').then((r) => r.data),
};

export const notificationService = {
  list: () => api.get<NotificationItem[]>('/notifications').then((r) => r.data),
  markRead: (id: number) => api.put<NotificationItem>(`/notifications/${id}/read`).then((r) => r.data),
  markAllRead: () => api.put('/notifications/read-all').then((r) => r.data),
};

export const adminService = {
  users: (params?: { role?: string; q?: string }) =>
    api.get<User[]>('/admin/users', { params }).then((r) => r.data),
  updateUser: (id: number, payload: { is_active?: boolean; role?: string; is_verified?: boolean }) =>
    api.put<User>(`/admin/users/${id}`, payload).then((r) => r.data),
  jobs: () => api.get<Job[]>('/admin/jobs').then((r) => r.data),
  moderateJob: (id: number, is_active: boolean) =>
    api.put(`/admin/jobs/${id}/moderate`, { is_active }).then((r) => r.data),
  activityLogs: (limit = 50) =>
    api.get<ActivityLogItem[]>('/admin/activity-logs', { params: { limit } }).then((r) => r.data),
};
