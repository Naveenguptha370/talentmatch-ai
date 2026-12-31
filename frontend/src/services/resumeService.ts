import { api } from './api';
import { ImprovementAssistant, ResumeAnalysis, ResumeDetail, ResumeSummary } from '../types';

export const resumeService = {
  list: () => api.get<ResumeSummary[]>('/resumes').then((r) => r.data),
  get: (id: number) => api.get<ResumeDetail>(`/resumes/${id}`).then((r) => r.data),
  upload: (file: File) => {
    const form = new FormData();
    form.append('file', file);
    return api
      .post<ResumeDetail>('/resumes/upload', form, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      .then((r) => r.data);
  },
  remove: (id: number) => api.delete(`/resumes/${id}`).then((r) => r.data),
  setPrimary: (id: number) => api.post(`/resumes/${id}/primary`).then((r) => r.data),
  analyze: (id: number, targetJobId?: number) =>
    api
      .post<ResumeAnalysis>(`/resumes/${id}/analyze`, targetJobId ? { target_job_id: targetJobId } : {})
      .then((r) => r.data),
  improve: (id: number, targetJobId?: number) =>
    api
      .post<ImprovementAssistant>(`/resumes/${id}/improve`, null, {
        params: targetJobId ? { target_job_id: targetJobId } : undefined,
      })
      .then((r) => r.data),
  downloadBlob: (id: number) =>
    api.get(`/resumes/${id}/download`, { responseType: 'blob' }).then((r) => r.data),
};
