import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Bar,
  BarChart,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import {
  ArrowRight,
  Award,
  Briefcase,
  CheckCircle2,
  FileText,
  Sparkles,
  Upload,
} from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import { dashboardService } from '../services/platformService';
import { CandidateDashboard as CandidateDashboardData } from '../types';
import { extractErrorMessage, formatRelativeTime, scoreColorClass } from '../utils/format';
import { EmptyState, ErrorBanner, LoadingScreen, StatCard } from '../components/ui/Primitives';
import { ScoreGauge } from '../components/ui/ScoreGauge';

const PIE_COLORS = ['#6366f1', '#10b981', '#0ea5e9', '#f59e0b', '#ec4899'];

export const CandidateDashboard: React.FC = () => {
  const { user } = useAuth();
  const [data, setData] = useState<CandidateDashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    dashboardService
      .candidate()
      .then(setData)
      .catch((err) => setError(extractErrorMessage(err)))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingScreen label="Loading candidate analytics..." />;
  if (error) return <ErrorBanner message={error} />;
  if (!data) return null;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
            Welcome back, {user?.full_name.split(' ')[0]}
          </h1>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            Track your estimated resume score, skill coverage, matches, and active applications.
          </p>
        </div>
        <div className="flex gap-2.5">
          <Link to="/resumes/upload" className="btn-secondary">
            <Upload className="h-4 w-4" /> Upload Resume
          </Link>
          <Link to="/jobs" className="btn-primary">
            <Sparkles className="h-4 w-4" /> Explore Matches
          </Link>
        </div>
      </div>

      {/* KPI Row */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          label="Resume Score (Est.)"
          value={data.resume_score != null ? `${data.resume_score}%` : '—'}
          icon={Award}
          hint={data.ats_score != null ? `ATS Est: ${data.ats_score}%` : 'Upload resume to score'}
          accent="indigo"
        />
        <StatCard
          label="Uploaded Resumes"
          value={data.uploaded_resumes}
          icon={FileText}
          hint={`${data.recommended_jobs_count} jobs analyzed`}
          accent="sky"
        />
        <StatCard
          label="Applications"
          value={data.applications_submitted}
          icon={Briefcase}
          hint={`${data.saved_jobs_count} saved jobs`}
          accent="amber"
        />
        <StatCard
          label="Shortlisted / Interview"
          value={data.shortlisted_count}
          icon={CheckCircle2}
          hint={`${data.unread_notifications} unread updates`}
          accent="emerald"
        />
      </div>

      {data.uploaded_resumes === 0 ? (
        <EmptyState
          icon={Upload}
          title="Upload your first resume to unlock AI insights"
          description="Drop in a PDF or DOCX resume to compute skill extraction, heuristic scoring, and hybrid job match recommendations."
          action={
            <Link to="/resumes/upload" className="btn-primary">
              Upload Resume Now
            </Link>
          }
        />
      ) : (
        <div className="grid lg:grid-cols-3 gap-6">
          {/* Score Breakdown */}
          <div className="card p-6 lg:col-span-2">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-base font-bold">Resume Score Breakdown</h2>
                <p className="text-xs text-slate-500">Heuristic estimate — not a guarantee of ATS performance.</p>
              </div>
              <Link to="/resumes/upload" className="text-xs font-semibold text-brand-600 hover:underline">
                View Full Report →
              </Link>
            </div>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.score_dimensions} margin={{ top: 8, right: 12, left: -16, bottom: 0 }}>
                  <XAxis dataKey="metric" tick={{ fontSize: 12 }} stroke="#94a3b8" />
                  <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} stroke="#94a3b8" />
                  <Tooltip
                    contentStyle={{
                      borderRadius: '12px',
                      border: '1px solid #e2e8f0',
                      fontSize: '12px',
                    }}
                  />
                  <Bar dataKey="score" fill="#6366f1" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Gauge + Skills Pie */}
          <div className="card p-6 flex flex-col items-center justify-between gap-4">
            <ScoreGauge
              score={data.resume_score || 0}
              label="Overall Estimate"
              subtitle={`ATS Indicator: ${data.ats_score || 0}%`}
            />
            {data.skills_breakdown.length > 0 && (
              <div className="w-full">
                <p className="text-xs font-semibold text-slate-500 text-center mb-2">Extracted Skills by Category</p>
                <div className="h-36">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={data.skills_breakdown}
                        dataKey="count"
                        nameKey="category"
                        cx="50%"
                        cy="50%"
                        innerRadius={32}
                        outerRadius={54}
                        paddingAngle={3}
                      >
                        {data.skills_breakdown.map((_, i) => (
                          <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
                <div className="flex flex-wrap justify-center gap-2 mt-1">
                  {data.skills_breakdown.map((s, i) => (
                    <span key={s.category} className="inline-flex items-center gap-1 text-[11px] text-slate-600 dark:text-slate-400">
                      <span className="h-2 w-2 rounded-full" style={{ backgroundColor: PIE_COLORS[i % PIE_COLORS.length] }} />
                      {s.category} ({s.count})
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Top Matches & Activity */}
      <div className="grid lg:grid-cols-3 gap-6">
        <div className="card p-6 lg:col-span-2">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold">Top Recommended Jobs</h2>
            <Link to="/jobs" className="text-xs font-semibold text-brand-600 hover:underline inline-flex items-center gap-1">
              See all <ArrowRight className="h-3 w-3" />
            </Link>
          </div>
          {data.top_matches.length === 0 ? (
            <p className="text-sm text-slate-500 py-6 text-center">No matches computed yet. Upload a resume to generate rankings.</p>
          ) : (
            <div className="divide-y divide-slate-100 dark:divide-slate-800">
              {data.top_matches.map((m) => (
                <Link
                  key={m.job_id}
                  to={`/jobs/${m.job_id}`}
                  className="flex items-center justify-between gap-4 py-3.5 hover:bg-slate-50 dark:hover:bg-slate-800/50 -mx-2 px-2 rounded-xl transition"
                >
                  <div className="min-w-0">
                    <p className="text-sm font-semibold text-slate-900 dark:text-white truncate">{m.title}</p>
                    <p className="text-xs text-slate-500 dark:text-slate-400">
                      {m.company} · {m.location} · {m.missing_count} skill gap(s)
                    </p>
                  </div>
                  <div className="text-right shrink-0">
                    <p className={`text-sm font-bold ${scoreColorClass(m.overall_score)}`}>{m.overall_score}%</p>
                    <p className="text-[11px] text-slate-400">match</p>
                  </div>
                </Link>
              ))}
            </div>
          )}
        </div>

        <div className="card p-6">
          <h2 className="text-base font-bold mb-4">Recent Activity</h2>
          {data.recent_activities.length === 0 ? (
            <p className="text-sm text-slate-500">No recent activity.</p>
          ) : (
            <ul className="space-y-3">
              {data.recent_activities.map((a) => (
                <li key={a.id} className="flex items-start justify-between gap-3 text-xs">
                  <div>
                    <p className="font-medium text-slate-800 dark:text-slate-200">{a.action.replace('.', ' · ')}</p>
                    {a.entity_type && <p className="text-slate-400 capitalize">{a.entity_type}</p>}
                  </div>
                  <span className="text-slate-400 shrink-0">{formatRelativeTime(a.created_at)}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  );
};
