import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { FileText } from 'lucide-react';
import { applicationService } from '../services/platformService';
import { Application } from '../types';
import { useToast } from '../contexts/ToastContext';
import { extractErrorMessage, formatDate, scoreColorClass, statusBadgeClass } from '../utils/format';
import { EmptyState, ErrorBanner, LoadingScreen } from '../components/ui/Primitives';

export const ApplicationTrackingPage: React.FC = () => {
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

  const handleWithdraw = async (id: number) => {
    if (!window.confirm('Withdraw this application?')) return;
    try {
      await applicationService.updateStatus(id, 'withdrawn');
      showToast('Application withdrawn.', 'info');
      load();
    } catch (err) {
      showToast(extractErrorMessage(err), 'error');
    }
  };

  if (loading) return <LoadingScreen label="Loading applications..." />;
  if (error) return <ErrorBanner message={error} />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Application Tracking</h1>
        <p className="text-sm text-slate-500 mt-1">Monitor live hiring stages and recruiter updates for every role you applied to.</p>
      </div>

      {apps.length === 0 ? (
        <EmptyState
          icon={FileText}
          title="No applications submitted yet"
          description="Explore matched jobs and submit an application with your primary resume."
          action={<Link to="/jobs" className="btn-primary">Browse Matched Jobs</Link>}
        />
      ) : (
        <div className="card overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-slate-50 dark:bg-slate-800/60 text-left text-xs font-semibold uppercase tracking-wider text-slate-500">
                <tr>
                  <th className="px-5 py-3.5">Role & Company</th>
                  <th className="px-5 py-3.5">Match</th>
                  <th className="px-5 py-3.5">Status</th>
                  <th className="px-5 py-3.5">Applied</th>
                  <th className="px-5 py-3.5 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {apps.map((a) => (
                  <tr key={a.id} className="hover:bg-slate-50/60 dark:hover:bg-slate-800/30">
                    <td className="px-5 py-4">
                      <Link to={`/jobs/${a.job_id}`} className="font-semibold hover:text-brand-600">{a.job_title}</Link>
                      <p className="text-xs text-slate-500">{a.company} · {a.location}</p>
                      {a.recruiter_notes && (
                        <p className="text-xs text-brand-600 dark:text-brand-400 mt-1">Note: {a.recruiter_notes}</p>
                      )}
                    </td>
                    <td className="px-5 py-4 font-bold">
                      {a.match_score != null ? (
                        <span className={scoreColorClass(a.match_score)}>{a.match_score}%</span>
                      ) : '—'}
                    </td>
                    <td className="px-5 py-4">
                      <span className={`inline-flex rounded-full border px-2.5 py-0.5 text-xs font-semibold capitalize ${statusBadgeClass(a.status)}`}>
                        {a.status.replace(/_/g, ' ')}
                      </span>
                    </td>
                    <td className="px-5 py-4 text-xs text-slate-500">{formatDate(a.applied_at)}</td>
                    <td className="px-5 py-4 text-right">
                      {a.status !== 'withdrawn' && a.status !== 'rejected' && a.status !== 'hired' && (
                        <button onClick={() => handleWithdraw(a.id)} className="text-xs font-medium text-rose-600 hover:underline">
                          Withdraw
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};
