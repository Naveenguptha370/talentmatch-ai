import React, { useEffect, useState } from 'react';
import { Users } from 'lucide-react';
import { applicationService } from '../services/platformService';
import { Application } from '../types';
import { useToast } from '../contexts/ToastContext';
import { extractErrorMessage, formatDate, scoreColorClass, statusBadgeClass } from '../utils/format';
import { EmptyState, ErrorBanner, LoadingScreen } from '../components/ui/Primitives';

const STAGES = ['applied', 'under_review', 'shortlisted', 'interview', 'hired', 'rejected'];

export const CandidateManagementPage: React.FC = () => {
  const { showToast } = useToast();
  const [apps, setApps] = useState<Application[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = () => {
    setLoading(true);
    applicationService
      .list()
      .then(setApps)
      .catch((err) => setError(extractErrorMessage(err)))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleStatusChange = async (id: number, status: string) => {
    try {
      await applicationService.updateStatus(id, status);
      showToast(`Candidate status updated to ${status.replace(/_/g, ' ')}.`, 'success');
      setApps((prev) => prev.map((a) => (a.id === id ? { ...a, status } : a)));
    } catch (err) {
      showToast(extractErrorMessage(err), 'error');
    }
  };

  if (loading) return <LoadingScreen label="Loading applicants..." />;
  if (error) return <ErrorBanner message={error} />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Candidate Management</h1>
        <p className="text-sm text-slate-500 mt-1">Review applicant profiles, AI match scores, and update hiring statuses.</p>
      </div>

      {apps.length === 0 ? (
        <EmptyState icon={Users} title="No applicants yet" description="Applications to your posted jobs will appear here automatically." />
      ) : (
        <div className="space-y-4">
          {apps.map((a) => (
            <div key={a.id} className="card p-5 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
              <div className="space-y-1.5 min-w-0">
                <div className="flex flex-wrap items-center gap-2">
                  <h2 className="text-base font-bold">{a.candidate_name}</h2>
                  <span className={`rounded-full border px-2.5 py-0.5 text-[11px] font-semibold capitalize ${statusBadgeClass(a.status)}`}>
                    {a.status.replace(/_/g, ' ')}
                  </span>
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

              <div className="flex flex-wrap items-center gap-4 shrink-0">
                <div className="text-right">
                  <p className={`text-xl font-bold ${a.match_score != null ? scoreColorClass(a.match_score) : 'text-slate-400'}`}>
                    {a.match_score != null ? `${a.match_score}%` : '—'}
                  </p>
                  <p className="text-[10px] uppercase text-slate-400">Match Score</p>
                </div>
                <select
                  value={a.status}
                  onChange={(e) => handleStatusChange(a.id, e.target.value)}
                  className="input-field w-44 py-2 text-xs font-medium"
                >
                  {STAGES.map((st) => (
                    <option key={st} value={st}>
                      {st.replace(/_/g, ' ').replace(/\b\w/g, (l) => l.toUpperCase())}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
