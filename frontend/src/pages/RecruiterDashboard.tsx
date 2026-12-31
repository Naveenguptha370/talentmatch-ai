import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { Briefcase, CheckCircle2, Pencil, PlusCircle, Sparkles, Trash2, Users } from 'lucide-react';
import { dashboardService } from '../services/platformService';
import { jobService } from '../services/jobService';
import { RecruiterDashboard as RecruiterDashboardData } from '../types';
import { useToast } from '../contexts/ToastContext';
import { extractErrorMessage, scoreColorClass, statusBadgeClass } from '../utils/format';
import { ErrorBanner, LoadingScreen, StatCard } from '../components/ui/Primitives';

export const RecruiterDashboard: React.FC = () => {
  const { showToast } = useToast();
  const [data, setData] = useState<RecruiterDashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = () => {
    setLoading(true);
    dashboardService
      .recruiter()
      .then(setData)
      .catch((err) => setError(extractErrorMessage(err)))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleDeleteJob = async (id: number, title: string) => {
    if (!window.confirm(`Delete job listing '${title}'?`)) return;
    try {
      await jobService.remove(id);
      showToast('Job deleted.', 'info');
      load();
    } catch (err) {
      showToast(extractErrorMessage(err), 'error');
    }
  };

  if (loading) return <LoadingScreen label="Loading recruiter hub..." />;
  if (error || !data) return <ErrorBanner message={error || 'Unable to load dashboard.'} />;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Recruiter Dashboard</h1>
          <p className="text-sm text-slate-500 mt-1">Manage active postings, review top-matched talent, and track hiring stages.</p>
        </div>
        <div className="flex gap-2">
          <Link to="/recruiter/candidates" className="btn-secondary">
            <Users className="h-4 w-4" /> Review Applicants
          </Link>
          <Link to="/recruiter/jobs/new" className="btn-primary">
            <PlusCircle className="h-4 w-4" /> Post New Job
          </Link>
        </div>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard label="Active Jobs" value={data.active_jobs} icon={Briefcase} hint={`${data.total_jobs} total postings`} accent="indigo" />
        <StatCard label="Applications" value={data.total_applications} icon={Users} hint={`${data.interviews_scheduled} interviews`} accent="sky" />
        <StatCard label="Shortlisted" value={data.shortlisted_candidates} icon={CheckCircle2} accent="emerald" />
        <StatCard label="Avg Match Score" value={`${data.average_match_score}%`} icon={Sparkles} accent="amber" />
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card p-6">
          <h2 className="text-base font-bold mb-4">Application Pipeline</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.application_pipeline}>
                <XAxis dataKey="stage" tick={{ fontSize: 11 }} stroke="#94a3b8" />
                <YAxis allowDecimals={false} tick={{ fontSize: 12 }} stroke="#94a3b8" />
                <Tooltip />
                <Bar dataKey="count" fill="#4f46e5" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold">Top Matching Candidates</h2>
            <Link to="/recruiter/candidates" className="text-xs font-semibold text-brand-600 hover:underline">Manage all →</Link>
          </div>
          {data.top_candidates.length === 0 ? (
            <p className="text-sm text-slate-500 py-8 text-center">No applicants yet.</p>
          ) : (
            <div className="divide-y divide-slate-100 dark:divide-slate-800">
              {data.top_candidates.map((c) => (
                <div key={c.application_id} className="py-3 flex items-center justify-between gap-3">
                  <div className="min-w-0">
                    <p className="text-sm font-semibold truncate">{c.candidate_name}</p>
                    <p className="text-xs text-slate-500 truncate">{c.job_title}</p>
                  </div>
                  <div className="flex items-center gap-2.5 shrink-0">
                    {c.match_score != null && (
                      <span className={`text-sm font-bold ${scoreColorClass(c.match_score)}`}>{c.match_score}%</span>
                    )}
                    <span className={`rounded-full border px-2 py-0.5 text-[11px] font-semibold capitalize ${statusBadgeClass(c.status)}`}>
                      {c.status.replace(/_/g, ' ')}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      <div className="card overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-100 dark:border-slate-800">
          <h2 className="text-base font-bold">Your Job Postings</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-slate-50 dark:bg-slate-800/60 text-left text-xs font-semibold uppercase text-slate-500">
              <tr>
                <th className="px-5 py-3">Title</th>
                <th className="px-5 py-3">Location</th>
                <th className="px-5 py-3">Applicants</th>
                <th className="px-5 py-3">Status</th>
                <th className="px-5 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {data.jobs_overview.map((j) => (
                <tr key={j.id}>
                  <td className="px-5 py-3.5">
                    <Link to={`/jobs/${j.id}`} className="font-semibold hover:text-brand-600">{j.title}</Link>
                    <p className="text-xs text-slate-500">{j.company}</p>
                  </td>
                  <td className="px-5 py-3.5 text-xs text-slate-600 dark:text-slate-400">{j.location}</td>
                  <td className="px-5 py-3.5 text-xs font-semibold">{j.application_count} ({j.shortlisted} shortlisted)</td>
                  <td className="px-5 py-3.5">
                    <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${j.is_active ? 'bg-emerald-50 text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-300' : 'bg-slate-100 text-slate-600'}`}>
                      {j.is_active ? 'Active' : 'Closed'}
                    </span>
                  </td>
                  <td className="px-5 py-3.5 text-right space-x-1">
                    <Link
                      to={`/recruiter/jobs/${j.id}/edit`}
                      className="inline-flex p-1.5 text-slate-400 hover:text-brand-600"
                      aria-label="Edit job"
                    >
                      <Pencil className="h-4 w-4" />
                    </Link>
                    <button onClick={() => handleDeleteJob(j.id, j.title)} className="inline-flex p-1.5 text-slate-400 hover:text-rose-600" aria-label="Delete job">
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
