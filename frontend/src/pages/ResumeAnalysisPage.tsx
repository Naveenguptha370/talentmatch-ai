import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  PolarAngleAxis,
  PolarGrid,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
} from 'recharts';
import {
  AlertTriangle,
  ArrowLeft,
  CheckCircle2,
  Download,
  RefreshCw,
  ShieldAlert,
  Sparkles,
  XCircle,
} from 'lucide-react';
import { jobService } from '../services/jobService';
import { resumeService } from '../services/resumeService';
import { ImprovementAssistant, Job, ResumeDetail } from '../types';
import { useToast } from '../contexts/ToastContext';
import { extractErrorMessage } from '../utils/format';
import { ErrorBanner, LoadingScreen } from '../components/ui/Primitives';
import { ScoreGauge } from '../components/ui/ScoreGauge';

export const ResumeAnalysisPage: React.FC = () => {
  const { id } = useParams();
  const { showToast } = useToast();
  const [resume, setResume] = useState<ResumeDetail | null>(null);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [targetJobId, setTargetJobId] = useState<string>('');
  const [assistant, setAssistant] = useState<ImprovementAssistant | null>(null);
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);
  const [loadingCoach, setLoadingCoach] = useState(false);
  const [error, setError] = useState('');

  const resumeId = Number(id);

  const load = () => {
    setLoading(true);
    resumeService
      .get(resumeId)
      .then(setResume)
      .catch((err) => setError(extractErrorMessage(err)))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    if (resumeId) load();
    jobService.list().then(setJobs).catch(() => {});
  }, [resumeId]);

  const handleReanalyze = async () => {
    setAnalyzing(true);
    try {
      await resumeService.analyze(resumeId, targetJobId ? Number(targetJobId) : undefined);
      showToast(
        targetJobId ? 'Resume re-analyzed against target job!' : 'Resume re-analyzed successfully.',
        'success'
      );
      load();
    } catch (err) {
      showToast(extractErrorMessage(err), 'error');
    } finally {
      setAnalyzing(false);
    }
  };

  const handleLoadCoach = async () => {
    setLoadingCoach(true);
    try {
      const data = await resumeService.improve(resumeId, targetJobId ? Number(targetJobId) : undefined);
      setAssistant(data);
    } catch (err) {
      showToast(extractErrorMessage(err), 'error');
    } finally {
      setLoadingCoach(false);
    }
  };

  const handleDownload = async () => {
    try {
      const blob = await resumeService.downloadBlob(resumeId);
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = resume?.original_filename || 'resume.pdf';
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      showToast(extractErrorMessage(err), 'error');
    }
  };

  if (loading) return <LoadingScreen label="Loading AI resume report..." />;
  if (error || !resume) return <ErrorBanner message={error || 'Resume not found.'} />;

  const analysis = resume.analysis;
  const radarData = analysis
    ? [
        { metric: 'Skills', score: analysis.skills_score },
        { metric: 'Experience', score: analysis.experience_score },
        { metric: 'Education', score: analysis.education_score },
        { metric: 'Keywords', score: analysis.keyword_score },
        { metric: 'Structure', score: analysis.structure_score },
        { metric: 'ATS Est.', score: analysis.ats_score },
      ]
    : [];

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <Link to="/resumes/upload" className="text-xs font-medium text-brand-600 hover:underline inline-flex items-center gap-1 mb-1">
            <ArrowLeft className="h-3.5 w-3.5" /> Back to Resumes
          </Link>
          <h1 className="text-2xl font-bold">{resume.original_filename}</h1>
          <p className="text-sm text-slate-500 mt-0.5">
            {resume.extracted_skills.length} extracted skills · {resume.parsed_data.word_count || 0} words · Est. {resume.parsed_data.estimated_years_experience || 0} yrs experience
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <select
            value={targetJobId}
            onChange={(e) => setTargetJobId(e.target.value)}
            className="input-field py-2 text-xs w-56"
            aria-label="Target job for tailoring"
          >
            <option value="">General Analysis (No Job)</option>
            {jobs.map((j) => (
              <option key={j.id} value={j.id}>
                Target: {j.title}
              </option>
            ))}
          </select>
          <button onClick={handleDownload} className="btn-secondary">
            <Download className="h-4 w-4" /> Download
          </button>
          <button onClick={handleReanalyze} disabled={analyzing} className="btn-primary">
            <RefreshCw className={`h-4 w-4 ${analyzing ? 'animate-spin' : ''}`} />
            {analyzing ? 'Analyzing...' : 'Re-analyze'}
          </button>
        </div>
      </div>

      {/* Explicit Disclaimer */}
      {analysis && (
        <div className="rounded-xl border border-amber-200 dark:border-amber-900 bg-amber-50/80 dark:bg-amber-950/30 p-4 flex items-start gap-3">
          <AlertTriangle className="h-5 w-5 text-amber-600 dark:text-amber-400 shrink-0 mt-0.5" />
          <p className="text-xs sm:text-sm text-amber-800 dark:text-amber-200">
            <strong>Estimate Notice:</strong> {analysis.disclaimer}
          </p>
        </div>
      )}

      {analysis && (
        <div className="grid lg:grid-cols-3 gap-6">
          <div className="card p-6 flex flex-col items-center justify-center gap-5">
            <div className="flex gap-6 items-center">
              <ScoreGauge score={analysis.overall_score} label="Overall" size={120} />
              <ScoreGauge score={analysis.ats_score} label="ATS Est." size={120} />
            </div>
            <p className="text-xs text-center text-slate-500 dark:text-slate-400">{analysis.summary_text}</p>
          </div>

          <div className="card p-6 lg:col-span-2">
            <h2 className="text-base font-bold mb-2">Multi-Dimensional Score Profile</h2>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <RadarChart data={radarData}>
                  <PolarGrid stroke="#cbd5e1" />
                  <PolarAngleAxis dataKey="metric" tick={{ fontSize: 12 }} />
                  <Tooltip />
                  <Radar name="Score" dataKey="score" stroke="#6366f1" fill="#6366f1" fillOpacity={0.35} />
                </RadarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      )}

      {/* Skills & ATS Checklist */}
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card p-6">
          <h2 className="text-base font-bold mb-3">Extracted Skills ({resume.extracted_skills.length})</h2>
          <div className="flex flex-wrap gap-2">
            {resume.extracted_skills.map((s) => (
              <span
                key={s.id}
                className="inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-medium bg-brand-50 text-brand-700 border border-brand-200 dark:bg-brand-950/60 dark:text-brand-300 dark:border-brand-800"
              >
                {s.skill_name}
                <span className="text-[10px] opacity-70 capitalize">· {s.category}</span>
              </span>
            ))}
          </div>
          {analysis && analysis.missing_skills.length > 0 && (
            <div className="mt-5 pt-4 border-t border-slate-100 dark:border-slate-800">
              <p className="text-xs font-semibold text-slate-600 dark:text-slate-300 mb-2">
                Common Missing Keywords (add only if genuinely known)
              </p>
              <div className="flex flex-wrap gap-2">
                {analysis.missing_skills.map((ms) => (
                  <span key={ms} className="rounded-full px-2.5 py-1 text-xs font-medium bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                    + {ms}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>

        {analysis && (
          <div className="card p-6">
            <h2 className="text-base font-bold mb-3">ATS Compatibility Indicators</h2>
            <div className="grid sm:grid-cols-2 gap-2.5">
              {Object.entries(analysis.ats_indicators).map(([k, passed]) => (
                <div key={k} className="flex items-center gap-2 text-xs p-2 rounded-lg bg-slate-50 dark:bg-slate-800/50">
                  {passed ? (
                    <CheckCircle2 className="h-4 w-4 text-emerald-500 shrink-0" />
                  ) : (
                    <XCircle className="h-4 w-4 text-rose-500 shrink-0" />
                  )}
                  <span className="capitalize">{k.replace(/_/g, ' ')}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Feedback */}
      {analysis && (
        <div className="grid lg:grid-cols-2 gap-6">
          <div className="card p-6">
            <h2 className="text-base font-bold mb-3">Formatting Feedback</h2>
            <ul className="space-y-2 text-sm text-slate-600 dark:text-slate-300 list-disc pl-5">
              {analysis.formatting_feedback.map((item, i) => <li key={i}>{item}</li>)}
            </ul>
          </div>
          <div className="card p-6">
            <h2 className="text-base font-bold mb-3">Improvement Suggestions</h2>
            <ul className="space-y-2 text-sm text-slate-600 dark:text-slate-300 list-disc pl-5">
              {analysis.improvement_suggestions.map((item, i) => <li key={i}>{item}</li>)}
            </ul>
          </div>
        </div>
      )}

      {/* AI Improvement Assistant */}
      <div className="card p-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-4">
          <div>
            <h2 className="text-base font-bold flex items-center gap-2">
              <Sparkles className="h-5 w-5 text-brand-600" /> AI Resume Improvement Assistant
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Strictly grounded in your parsed resume — never fabricates experience, education, or qualifications.
            </p>
          </div>
          <button onClick={handleLoadCoach} disabled={loadingCoach} className="btn-primary">
            {loadingCoach ? 'Generating...' : assistant ? 'Refresh Guidance' : 'Generate Tailoring Plan'}
          </button>
        </div>
        {assistant && (
          <div className="space-y-4 pt-3 border-t border-slate-100 dark:border-slate-800">
            <div className="rounded-xl bg-slate-50 dark:bg-slate-800/60 p-3.5 text-xs flex items-start gap-2 text-slate-600 dark:text-slate-300">
              <ShieldAlert className="h-4 w-4 text-brand-600 shrink-0 mt-0.5" />
              <span>{assistant.non_fabrication_notice} (Provider: {assistant.provider})</span>
            </div>
            <div>
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-1.5">Suggested Summary Template</h3>
              <p className="text-sm text-slate-800 dark:text-slate-200 bg-brand-50/50 dark:bg-brand-950/30 rounded-xl p-4 border border-brand-100 dark:border-brand-900">
                {assistant.summary_suggestion}
              </p>
            </div>
            <div className="grid md:grid-cols-2 gap-4 text-sm">
              <div>
                <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-1.5">Experience Improvements</h3>
                <ul className="list-disc pl-5 space-y-1 text-slate-600 dark:text-slate-300">
                  {assistant.experience_improvements.map((x, i) => <li key={i}>{x}</li>)}
                </ul>
              </div>
              <div>
                <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-1.5">Project Recommendations</h3>
                <ul className="list-disc pl-5 space-y-1 text-slate-600 dark:text-slate-300">
                  {assistant.project_recommendations.map((x, i) => <li key={i}>{x}</li>)}
                </ul>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
