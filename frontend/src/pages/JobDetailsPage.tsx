import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowLeft, Bookmark, CheckCircle2, MapPin, Send, Sparkles } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import { useToast } from '../contexts/ToastContext';
import { jobService } from '../services/jobService';
import { applicationService, matchingService } from '../services/platformService';
import { Job, JobMatch } from '../types';
import { extractErrorMessage, formatCurrencyRange, formatDate } from '../utils/format';
import { ErrorBanner, LoadingScreen } from '../components/ui/Primitives';
import { ScoreGauge } from '../components/ui/ScoreGauge';

export const JobDetailsPage: React.FC = () => {
  const { id } = useParams();
  const jobId = Number(id);
  const { user } = useAuth();
  const { showToast } = useToast();

  const [job, setJob] = useState<Job | null>(null);
  const [match, setMatch] = useState<JobMatch | null>(null);
  const [coverLetter, setCoverLetter] = useState('');
  const [loading, setLoading] = useState(true);
  const [applying, setApplying] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    const load = async () => {
      setLoading(true);
      try {
        const j = await jobService.get(jobId);
        setJob(j);
        if (user?.role === 'candidate') {
          matchingService.forJob(jobId).then(setMatch).catch(() => {});
        }
      } catch (err) {
        setError(extractErrorMessage(err));
      } finally {
        setLoading(false);
      }
    };
    if (jobId) load();
  }, [jobId, user?.role]);

  const handleApply = async (e: React.FormEvent) => {
    e.preventDefault();
    setApplying(true);
    try {
      await applicationService.apply({ job_id: jobId, cover_letter: coverLetter.trim() || undefined });
      showToast('Application submitted successfully!', 'success');
      setJob((prev) => (prev ? { ...prev, has_applied: true, application_count: prev.application_count + 1 } : prev));
    } catch (err) {
      showToast(extractErrorMessage(err), 'error');
    } finally {
      setApplying(false);
    }
  };

  const handleSave = async () => {
    if (!job) return;
    try {
      const res = await jobService.toggleSave(job.id);
      showToast(res.message, 'info');
      setJob({ ...job, is_saved: !job.is_saved });
    } catch (err) {
      showToast(extractErrorMessage(err), 'error');
    }
  };

  if (loading) return <LoadingScreen label="Loading job details..." />;
  if (error || !job) return <ErrorBanner message={error || 'Job not found.'} />;

  return (
    <div className="space-y-6">
      <Link to="/jobs" className="text-xs font-medium text-brand-600 hover:underline inline-flex items-center gap-1">
        <ArrowLeft className="h-3.5 w-3.5" /> Back to Jobs
      </Link>

      <div className="grid lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <div className="card p-6 sm:p-8">
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <h1 className="text-2xl font-bold text-slate-900 dark:text-white">{job.title}</h1>
                <p className="mt-1.5 text-sm text-slate-600 dark:text-slate-400 flex flex-wrap items-center gap-x-3 gap-y-1">
                  <span className="font-semibold text-slate-900 dark:text-slate-100">{job.company}</span>
                  <span className="inline-flex items-center gap-1"><MapPin className="h-3.5 w-3.5" />{job.location}</span>
                  <span className="capitalize">{job.employment_type}</span>
                </p>
                <p className="mt-2 text-sm font-semibold text-emerald-600 dark:text-emerald-400">
                  {formatCurrencyRange(job.salary_min, job.salary_max, job.currency)} · {job.experience_min}–{job.experience_max} yrs experience
                </p>
              </div>
              <button onClick={handleSave} className="btn-secondary">
                <Bookmark className="h-4 w-4" fill={job.is_saved ? 'currentColor' : 'none'} />
                {job.is_saved ? 'Saved' : 'Save'}
              </button>
            </div>

            <div className="mt-6 pt-6 border-t border-slate-100 dark:border-slate-800 space-y-4">
              <div>
                <h2 className="text-sm font-bold uppercase tracking-wider text-slate-500 mb-2">Description</h2>
                <p className="text-sm text-slate-700 dark:text-slate-300 whitespace-pre-line leading-relaxed">{job.description}</p>
              </div>
              {job.requirements && (
                <div>
                  <h2 className="text-sm font-bold uppercase tracking-wider text-slate-500 mb-2">Requirements</h2>
                  <p className="text-sm text-slate-700 dark:text-slate-300 whitespace-pre-line leading-relaxed">{job.requirements}</p>
                </div>
              )}
              <div>
                <h2 className="text-sm font-bold uppercase tracking-wider text-slate-500 mb-2">Target Skills</h2>
                <div className="flex flex-wrap gap-2">
                  {job.skills.map((s) => (
                    <span
                      key={s.id}
                      className={`rounded-full px-3 py-1 text-xs font-medium border ${
                        s.is_required
                          ? 'bg-brand-50 text-brand-700 border-brand-200 dark:bg-brand-950/60 dark:text-brand-300 dark:border-brand-800'
                          : 'bg-slate-50 text-slate-600 border-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:border-slate-700'
                      }`}
                    >
                      {s.skill_name} {s.is_required ? '(Req)' : '(Nice to have)'}
                    </span>
                  ))}
                </div>
              </div>
              <p className="text-xs text-slate-400">
                Posted {formatDate(job.posted_date)} · {job.application_count} applicant(s)
              </p>
            </div>
          </div>

          {user?.role === 'candidate' && (
            <div className="card p-6">
              <h2 className="text-base font-bold mb-3">Submit Your Application</h2>
              {job.has_applied ? (
                <div className="rounded-xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-800 p-4 flex items-center gap-2.5 text-sm text-emerald-700 dark:text-emerald-300">
                  <CheckCircle2 className="h-5 w-5" />
                  <span>You have already applied to this role. Track its progress in <Link to="/applications" className="underline font-semibold">Applications</Link>.</span>
                </div>
              ) : (
                <form onSubmit={handleApply} className="space-y-4">
                  <textarea
                    value={coverLetter}
                    onChange={(e) => setCoverLetter(e.target.value)}
                    rows={4}
                    placeholder="Optional short note explaining why your real experience fits this role..."
                    className="input-field"
                  />
                  <button type="submit" disabled={applying} className="btn-primary">
                    <Send className="h-4 w-4" />
                    {applying ? 'Submitting...' : 'Apply Now with Primary Resume'}
                  </button>
                </form>
              )}
            </div>
          )}
        </div>

        {/* Side match card */}
        <div className="space-y-4">
          {match && (
            <div className="card p-6 space-y-4">
              <h2 className="text-base font-bold flex items-center gap-2">
                <Sparkles className="h-4 w-4 text-brand-600" /> Explainable Match Score
              </h2>
              <div className="flex justify-center">
                <ScoreGauge score={match.overall_score} label="Compatibility" subtitle={match.algorithm_version} />
              </div>
              <div className="space-y-2 text-xs">
                {[
                  { label: 'Skill Overlap (40%)', val: match.skill_match_score },
                  { label: 'TF-IDF Cosine (25%)', val: match.tfidf_score },
                  { label: 'Semantic Similarity (20%)', val: match.semantic_score },
                  { label: 'Experience Fit (15%)', val: match.experience_score },
                ].map((row) => (
                  <div key={row.label}>
                    <div className="flex justify-between mb-1">
                      <span className="text-slate-600 dark:text-slate-400">{row.label}</span>
                      <span className="font-semibold">{row.val}%</span>
                    </div>
                    <div className="h-1.5 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
                      <div className="h-full rounded-full bg-brand-600" style={{ width: `${Math.min(100, row.val)}%` }} />
                    </div>
                  </div>
                ))}
              </div>
              {match.missing_skills.length > 0 && (
                <div className="pt-3 border-t border-slate-100 dark:border-slate-800">
                  <p className="text-xs font-semibold mb-1.5">Missing Skills</p>
                  <div className="flex flex-wrap gap-1.5">
                    {match.missing_skills.map((ms) => (
                      <span key={ms} className="rounded-full bg-rose-50 text-rose-700 dark:bg-rose-950/50 dark:text-rose-300 px-2 py-0.5 text-[11px]">
                        {ms}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
