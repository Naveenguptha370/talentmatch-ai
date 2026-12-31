import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Bookmark, Briefcase, MapPin, RefreshCw, Search, Sparkles } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import { useToast } from '../contexts/ToastContext';
import { jobService } from '../services/jobService';
import { matchingService } from '../services/platformService';
import { Job, JobMatch } from '../types';
import { extractErrorMessage, formatCurrencyRange, scoreColorClass } from '../utils/format';
import { EmptyState, ErrorBanner, LoadingScreen } from '../components/ui/Primitives';

export const JobRecommendationsPage: React.FC = () => {
  const { user } = useAuth();
  const { showToast } = useToast();
  const isCandidate = user?.role === 'candidate';

  const [matches, setMatches] = useState<JobMatch[]>([]);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [mode, setMode] = useState<'matched' | 'all' | 'saved'>(isCandidate ? 'matched' : 'all');
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState('');

  // Filters
  const [query, setQuery] = useState('');
  const [location, setLocation] = useState('');
  const [empType, setEmpType] = useState('');
  const [minSalary, setMinSalary] = useState('');
  const [maxExp, setMaxExp] = useState('');

  const loadData = async () => {
    setLoading(true);
    setError('');
    try {
      if (mode === 'saved') {
        const savedList = await jobService.saved();
        setJobs(savedList);
        return;
      }
      if (mode === 'matched' && isCandidate) {
        try {
          const recs = await matchingService.recommendations({
            location: location || undefined,
            employment_type: empType || undefined,
            min_salary: minSalary ? Number(minSalary) : undefined,
            max_experience: maxExp ? Number(maxExp) : undefined,
          });
          setMatches(recs);
          return;
        } catch {
          // Candidate likely has no resume yet — fall back to all jobs smoothly
          setMode('all');
        }
      }
      const list = await jobService.list({
        q: query || undefined,
        location: location || undefined,
        employment_type: empType || undefined,
        min_salary: minSalary ? Number(minSalary) : undefined,
        max_experience: maxExp ? Number(maxExp) : undefined,
      });
      setJobs(list);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [mode]);

  const handleRecalculate = async () => {
    setRefreshing(true);
    try {
      const updated = await matchingService.analyze();
      setMatches(updated);
      setMode('matched');
      showToast(`Computed hybrid scores for ${updated.length} job(s)!`, 'success');
    } catch (err) {
      showToast(extractErrorMessage(err), 'error');
    } finally {
      setRefreshing(false);
    }
  };

  const handleToggleSave = async (jobId: number) => {
    try {
      const res = await jobService.toggleSave(jobId);
      showToast(res.message, 'info');
      setJobs((prev) => prev.map((j) => (j.id === jobId ? { ...j, is_saved: !j.is_saved } : j)));
      setMatches((prev) =>
        prev.map((m) => (m.job && m.job.id === jobId ? { ...m, job: { ...m.job, is_saved: !m.job.is_saved } } : m))
      );
    } catch (err) {
      showToast(extractErrorMessage(err), 'error');
    }
  };

  const displayedMatches = matches.filter((m) => {
    if (!query.trim()) return true;
    const t = query.toLowerCase();
    return (
      m.job?.title.toLowerCase().includes(t) ||
      m.job?.company.toLowerCase().includes(t) ||
      m.matched_skills.some((s) => s.toLowerCase().includes(t))
    );
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">
            {mode === 'matched'
              ? 'Intelligent Job Matches'
              : mode === 'saved'
                ? 'Saved Jobs'
                : 'Browse Open Positions'}
          </h1>
          <p className="text-sm text-slate-500 mt-1">
            Ranked using hybrid TF-IDF cosine, semantic similarity, skill overlap, and experience relevance.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => setMode(mode === 'saved' ? (isCandidate ? 'matched' : 'all') : 'saved')}
            className={mode === 'saved' ? 'btn-primary' : 'btn-secondary'}
          >
            <Bookmark className="h-4 w-4" fill={mode === 'saved' ? 'currentColor' : 'none'} />
            Saved
          </button>
          {isCandidate && (
            <>
              <button
                onClick={() => setMode(mode === 'matched' ? 'all' : 'matched')}
                className="btn-secondary"
              >
                {mode === 'matched' ? 'Browse All Jobs' : 'View Ranked Matches'}
              </button>
              <button onClick={handleRecalculate} disabled={refreshing} className="btn-primary">
                <RefreshCw className={`h-4 w-4 ${refreshing ? 'animate-spin' : ''}`} />
                {refreshing ? 'Matching...' : 'Recalculate Matches'}
              </button>
            </>
          )}
        </div>
      </div>

      {/* Filters */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          loadData();
        }}
        className="card p-4 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-3"
      >
        <div className="relative lg:col-span-2">
          <Search className="h-4 w-4 text-slate-400 absolute left-3 top-3" />
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Title, company, or skill..."
            className="input-field pl-9"
          />
        </div>
        <input
          value={location}
          onChange={(e) => setLocation(e.target.value)}
          placeholder="Location"
          className="input-field"
        />
        <select value={empType} onChange={(e) => setEmpType(e.target.value)} className="input-field">
          <option value="">All Job Types</option>
          <option value="full-time">Full-time</option>
          <option value="part-time">Part-time</option>
          <option value="contract">Contract</option>
          <option value="internship">Internship</option>
          <option value="remote">Remote</option>
        </select>
        <input
          type="number"
          min={0}
          value={minSalary}
          onChange={(e) => setMinSalary(e.target.value)}
          placeholder="Min Salary ($)"
          className="input-field"
        />
        <div className="flex gap-2">
          <input
            type="number"
            min={0}
            value={maxExp}
            onChange={(e) => setMaxExp(e.target.value)}
            placeholder="Max Yrs"
            className="input-field"
          />
          <button type="submit" className="btn-primary px-3 shrink-0">
            Filter
          </button>
        </div>
      </form>

      {error && <ErrorBanner message={error} />}

      {loading ? (
        <LoadingScreen label="Ranking job opportunities..." />
      ) : mode === 'matched' ? (
        displayedMatches.length === 0 ? (
          <EmptyState
            icon={Sparkles}
            title="No matching jobs found"
            description="Try relaxing your filters or uploading a resume to compute personalized compatibility scores."
          />
        ) : (
          <div className="space-y-4">
            {displayedMatches.map((m) =>
              m.job ? (
                <div key={m.id} className="card p-5 hover:border-brand-300 dark:hover:border-brand-700 transition">
                  <div className="flex flex-col md:flex-row md:items-start justify-between gap-4">
                    <div className="min-w-0 flex-1">
                      <div className="flex flex-wrap items-center gap-2">
                        <Link to={`/jobs/${m.job.id}`} className="text-lg font-bold text-slate-900 dark:text-white hover:text-brand-600">
                          {m.job.title}
                        </Link>
                        {m.job.is_remote && (
                          <span className="rounded-full bg-sky-50 text-sky-700 dark:bg-sky-950/60 dark:text-sky-300 px-2.5 py-0.5 text-[11px] font-semibold">
                            Remote
                          </span>
                        )}
                        <span className="rounded-full bg-slate-100 dark:bg-slate-800 px-2.5 py-0.5 text-[11px] font-medium capitalize">
                          {m.job.employment_type}
                        </span>
                      </div>
                      <p className="text-sm text-slate-600 dark:text-slate-400 mt-1 flex flex-wrap items-center gap-x-3 gap-y-1">
                        <span className="font-medium text-slate-800 dark:text-slate-200">{m.job.company}</span>
                        <span className="inline-flex items-center gap-1"><MapPin className="h-3.5 w-3.5" />{m.job.location}</span>
                        <span>{formatCurrencyRange(m.job.salary_min, m.job.salary_max, m.job.currency)}</span>
                        <span>{m.job.experience_min}–{m.job.experience_max} yrs</span>
                      </p>
                      <p className="mt-3 text-xs text-slate-500 dark:text-slate-400">{m.explanation}</p>
                      <div className="mt-3 flex flex-wrap gap-1.5">
                        {m.matched_skills.slice(0, 6).map((sk) => (
                          <span key={sk} className="rounded-full bg-emerald-50 text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-300 px-2.5 py-0.5 text-[11px] font-medium">
                            ✓ {sk}
                          </span>
                        ))}
                        {m.missing_skills.slice(0, 4).map((sk) => (
                          <span key={sk} className="rounded-full bg-rose-50 text-rose-700 dark:bg-rose-950/50 dark:text-rose-300 px-2.5 py-0.5 text-[11px] font-medium">
                            Missing: {sk}
                          </span>
                        ))}
                      </div>
                    </div>

                    <div className="flex md:flex-col items-center md:items-end gap-3 shrink-0">
                      <div className="text-center md:text-right">
                        <p className={`text-3xl font-extrabold ${scoreColorClass(m.overall_score)}`}>{m.overall_score}%</p>
                        <p className="text-[11px] font-medium text-slate-400 uppercase">Hybrid Match</p>
                      </div>
                      <div className="flex items-center gap-2">
                        <button
                          onClick={() => handleToggleSave(m.job!.id)}
                          className={`p-2 rounded-xl border transition ${
                            m.job.is_saved
                              ? 'bg-brand-50 border-brand-200 text-brand-600 dark:bg-brand-950/50'
                              : 'border-slate-200 dark:border-slate-700 text-slate-400 hover:text-brand-600'
                          }`}
                          aria-label="Save job"
                        >
                          <Bookmark className="h-4 w-4" fill={m.job.is_saved ? 'currentColor' : 'none'} />
                        </button>
                        <Link to={`/jobs/${m.job.id}`} className="btn-primary py-2">
                          {m.job.has_applied ? 'Applied' : 'View & Apply'}
                        </Link>
                      </div>
                    </div>
                  </div>
                </div>
              ) : null
            )}
          </div>
        )
      ) : jobs.length === 0 ? (
        <EmptyState icon={Briefcase} title="No jobs match your filters" description="Adjust search terms or clear filters to browse more roles." />
      ) : (
        <div className="grid md:grid-cols-2 gap-4">
          {jobs.map((j) => (
            <div key={j.id} className="card p-5 flex flex-col justify-between gap-4">
              <div>
                <div className="flex items-start justify-between gap-3">
                  <Link to={`/jobs/${j.id}`} className="text-base font-bold hover:text-brand-600">
                    {j.title}
                  </Link>
                  <button
                    onClick={() => handleToggleSave(j.id)}
                    className={j.is_saved ? 'text-brand-600' : 'text-slate-400 hover:text-brand-600'}
                    aria-label="Save job"
                  >
                    <Bookmark className="h-4 w-4" fill={j.is_saved ? 'currentColor' : 'none'} />
                  </button>
                </div>
                <p className="text-xs text-slate-500 mt-1">
                  {j.company} · {j.location} · {formatCurrencyRange(j.salary_min, j.salary_max, j.currency)}
                </p>
                <p className="text-sm text-slate-600 dark:text-slate-400 mt-3 line-clamp-2">{j.description}</p>
                <div className="mt-3 flex flex-wrap gap-1.5">
                  {j.skills.slice(0, 5).map((s) => (
                    <span key={s.id} className="rounded-full bg-slate-100 dark:bg-slate-800 px-2.5 py-0.5 text-[11px] font-medium">
                      {s.skill_name}
                    </span>
                  ))}
                </div>
              </div>
              <div className="flex items-center justify-between pt-3 border-t border-slate-100 dark:border-slate-800">
                <span className="text-xs text-slate-400 capitalize">{j.employment_type} · {j.experience_min}–{j.experience_max} yrs</span>
                <Link to={`/jobs/${j.id}`} className="btn-primary py-1.5 px-3 text-xs">
                  View Details
                </Link>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
