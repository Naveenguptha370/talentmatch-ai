import React, { useEffect, useState } from 'react';
import { Download, MessageSquare, Users } from 'lucide-react';
import { applicationService } from '../services/platformService';
import { resumeService } from '../services/resumeService';
import { Application } from '../types';
import { useToast } from '../contexts/ToastContext';
import { extractErrorMessage, formatDate, scoreColorClass, statusBadgeClass } from '../utils/format';
import { EmptyState, ErrorBanner, LoadingScreen } from '../components/ui/Primitives';

const STAGES = ['applied', 'under_review', 'shortlisted', 'interview', 'hired', 'rejected'];

export const CandidateManagementPage: React.FC = () => {
  const { showToast } = useToast();
  const [apps, setApps] = useState<Application[]>([]);
  const [statusFilter, setStatusFilter] = useState('');
  const [notesDraft, setNotesDraft] = useState<Record<number, string>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = () => {
    setLoading(true);
    applicationService
      .list(statusFilter ? { status: statusFilter } : undefined)
      .then((list) => {
        setApps(list);
        const drafts: Record<number, string> = {};
        list.forEach((a) => {
          drafts[a.id] = a.recruiter_notes || '';
        });
        setNotesDraft(drafts);
      })
      .catch((err) => setError(extractErrorMessage(err)))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, [statusFilter]);

  const handleStatusChange = async (id: number, status: string) => {
    try {
      await applicationService.updateStatus(id, status, notesDraft[id]);
      showToast(`Candidate status updated to ${status.replace(/_/g, ' ')}.`, 'success');
      setApps((prev) => prev.map((a) => (a.id === id ? { ...a, status, recruiter_notes: notesDraft[id] } : a)));
    } catch (err) {
      showToast(extractErrorMessage(err), 'error');
    }
  };

  const handleSaveNotes = async (a: Application) => {
    try {
      await applicationService.updateStatus(a.id, a.status, notesDraft[a.id] || '');
      showToast('Recruiter notes saved.', 'success');
      setApps((prev) => prev.map((item) => (item.id === a.id ? { ...item, recruiter_notes: notesDraft[a.id] } : item)));
    } catch (err) {
      showToast(extractErrorMessage(err), 'error');
    }
  };

  const handleDownloadResume = async (resumeId: number, candidateName: string) => {
    try {
      const blob = await resumeService.downloadBlob(resumeId);
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `${candidateName.replace(/\s+/g, '_')}_resume.pdf`;
      link.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      showToast(extractErrorMessage(err), 'error');
    }
  };

  if (loading) return <LoadingScreen label="Loading applicants..." />;
  if (error) return <ErrorBanner message={error} />;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Candidate Management</h1>
          <p className="text-sm text-slate-500 mt-1">Review applicant profiles, AI match scores, cover letters, resumes, and notes.</p>
        </div>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="input-field w-48 text-xs font-medium"
        >
          <option value="">All Stages</option>
          {STAGES.map((st) => (
            <option key={st} value={st}>
              {st.replace(/_/g, ' ').replace(/\b\w/g, (l) => l.toUpperCase())}
            </option>
          ))}
        </select>
      </div>

      {apps.length === 0 ? (
        <EmptyState icon={Users} title="No applicants found" description="Applications matching your current filter will appear here." />
      ) : (
        <div className="space-y-4">
          {apps.map((a) => (
            <div key={a.id} className="card p-5 space-y-4">
              <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
                <div className="space-y-1.5 min-w-0">
                  <div className="flex flex-wrap items-center gap-2">
                    <h2 className="text-base font-bold">{a.candidate_name}</h2>
                    <span className={`rounded-full border px-2.5 py-0.5 text-[11px] font-semibold capitalize ${statusBadgeClass(a.status)}`}>
                      {a.status.replace(/_/g, ' ')}
                    </span>
                    {a.resume_score != null && (
                      <span className="rounded-full bg-brand-50 dark:bg-brand-950/60 text-brand-700 dark:text-brand-300 px-2.5 py-0.5 text-[11px] font-semibold">
                        Resume Est: {a.resume_score}
                      </span>
                    )}
                  </div>
                  <p className="text-xs text-slate-500">
                    {a.candidate_email} · Applied to <strong>{a.job_title}</strong> on {formatDate(a.applied_at)}
                  </p>
                  {a.candidate_skills.length > 0 && (
                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {a.candidate_skills.slice(0, 8).map((s) => (
                        <span key={s} className="rounded-full bg-slate-100 dark:bg-slate-800 px-2 py-0.5 text-[11px] font-medium">
                          {s}
                        </span>
                      ))}
                    </div>
                  )}
                </div>

                <div className="flex flex-wrap items-center gap-3 shrink-0">
                  <div className="text-right">
                    <p className={`text-xl font-bold ${a.match_score != null ? scoreColorClass(a.match_score) : 'text-slate-400'}`}>
                      {a.match_score != null ? `${a.match_score}%` : '—'}
                    </p>
                    <p className="text-[10px] uppercase text-slate-400">Match Score</p>
                  </div>
                  {a.resume_id && (
                    <button
                      onClick={() => handleDownloadResume(a.resume_id!, a.candidate_name || 'candidate')}
                      className="btn-secondary py-2 px-3 text-xs"
                    >
                      <Download className="h-3.5 w-3.5" /> Resume
                    </button>
                  )}
                  <select
                    value={a.status}
                    onChange={(e) => handleStatusChange(a.id, e.target.value)}
                    className="input-field w-40 py-2 text-xs font-medium"
                  >
                    {STAGES.map((st) => (
                      <option key={st} value={st}>
                        {st.replace(/_/g, ' ').replace(/\b\w/g, (l) => l.toUpperCase())}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              {a.cover_letter && (
                <div className="rounded-xl bg-slate-50 dark:bg-slate-800/50 p-3 text-xs text-slate-600 dark:text-slate-300">
                  <span className="font-semibold text-slate-700 dark:text-slate-200">Cover Letter:</span> {a.cover_letter}
                </div>
              )}

              <div className="flex flex-col sm:flex-row gap-2 pt-2 border-t border-slate-100 dark:border-slate-800">
                <div className="relative flex-1">
                  <MessageSquare className="h-3.5 w-3.5 text-slate-400 absolute left-3 top-3" />
                  <input
                    value={notesDraft[a.id] ?? ''}
                    onChange={(e) => setNotesDraft((prev) => ({ ...prev, [a.id]: e.target.value }))}
                    placeholder="Add internal review notes (visible on candidate's tracking card)..."
                    className="input-field pl-9 py-2 text-xs"
                  />
                </div>
                <button onClick={() => handleSaveNotes(a)} className="btn-secondary py-2 px-3 text-xs shrink-0">
                  Save Notes
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
