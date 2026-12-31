import React from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  ArrowRight,
  BarChart3,
  CheckCircle2,
  FileSearch,
  Lock,
  ShieldCheck,
  Sparkles,
  Target,
  Users,
} from 'lucide-react';

const FEATURES = [
  {
    icon: FileSearch,
    title: 'Smart PDF & DOCX Parsing',
    description:
      'Extracts contact info, skills, experience, education, projects, and certifications into a normalized SQLite database while keeping uploaded files private.',
  },
  {
    icon: BarChart3,
    title: 'Heuristic Resume Scoring',
    description:
      'Evaluates skills coverage, experience cues, education, structure, keywords, and ATS indicators with clear explanations — never fake guarantees.',
  },
  {
    icon: Target,
    title: 'Explainable Job Matching',
    description:
      'Hybrid engine blending TF-IDF cosine similarity (25%), semantic similarity (20%), weighted skill overlap (40%), and experience fit (15%).',
  },
  {
    icon: Sparkles,
    title: 'Non-Fabricating AI Coach',
    description:
      'Recommends missing keywords, stronger action verbs, and tailoring checklists strictly grounded in your real experience and education.',
  },
  {
    icon: Users,
    title: 'Recruiter Hiring Hub',
    description:
      'Full job listing CRUD, ranked applicant pipelines, match scores, shortlisting, interview tracking, and instant status notifications.',
  },
  {
    icon: Lock,
    title: 'Zero localStorage Security',
    description:
      'Argon2id hashing, in-memory JWT access tokens, SHA-256 hashed HttpOnly refresh cookies, RBAC, rate limiting, and private file storage.',
  },
];

export const LandingPage: React.FC = () => (
  <div>
    {/* Hero */}
    <section className="relative overflow-hidden py-20 sm:py-28">
      <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top,_rgba(99,102,241,0.14),_transparent_55%)] pointer-events-none" />
      <div className="max-w-7xl mx-auto px-4 sm:px-6 relative">
        <motion.div
          initial={{ opacity: 0, y: 18 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.55 }}
          className="text-center max-w-3xl mx-auto"
        >
          <span className="inline-flex items-center gap-2 rounded-full bg-brand-50 dark:bg-brand-950/60 border border-brand-200 dark:border-brand-800 px-3.5 py-1 text-xs font-semibold text-brand-700 dark:text-brand-300 mb-6">
            <Sparkles className="h-3.5 w-3.5" /> Full-Stack AI Career Platform · FastAPI + React + SQLite
          </span>
          <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight text-slate-900 dark:text-white leading-[1.08]">
            Analyze resumes honestly.{' '}
            <span className="bg-gradient-to-r from-brand-600 to-indigo-400 bg-clip-text text-transparent">
              Match roles intelligently.
            </span>
          </h1>
          <p className="mt-6 text-lg text-slate-600 dark:text-slate-300 leading-relaxed">
            Upload your PDF or DOCX resume for multi-dimensional NLP insights, explainable job compatibility
            scores, and non-fabricating improvement guidance — all backed by a secure, zero-localStorage
            architecture.
          </p>
          <div className="mt-9 flex flex-wrap items-center justify-center gap-3.5">
            <Link to="/register" className="btn-primary px-6 py-3 text-base">
              Start Free Analysis <ArrowRight className="h-4 w-4" />
            </Link>
            <Link to="/login" className="btn-secondary px-6 py-3 text-base">
              Sign In to Workspace
            </Link>
          </div>
          <div className="mt-8 flex flex-wrap items-center justify-center gap-x-6 gap-y-2 text-xs font-medium text-slate-500 dark:text-slate-400">
            <span className="inline-flex items-center gap-1.5">
              <CheckCircle2 className="h-4 w-4 text-emerald-500" /> Candidate, Recruiter & Admin Roles
            </span>
            <span className="inline-flex items-center gap-1.5">
              <CheckCircle2 className="h-4 w-4 text-emerald-500" /> Private File Uploads
            </span>
            <span className="inline-flex items-center gap-1.5">
              <CheckCircle2 className="h-4 w-4 text-emerald-500" /> Explainable Hybrid NLP
            </span>
          </div>
        </motion.div>

        {/* Demo Credentials Preview Card */}
        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.65, delay: 0.12 }}
          className="mt-14 max-w-4xl mx-auto card p-6 sm:p-8"
        >
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-100 dark:border-slate-800 pb-4 mb-5">
            <div>
              <h2 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
                <ShieldCheck className="h-5 w-5 text-brand-600" /> Seeded Demo Accounts (Development)
              </h2>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                Explore every role immediately once the FastAPI backend is running.
              </p>
            </div>
            <Link to="/login" className="text-xs font-semibold text-brand-600 hover:text-brand-700 inline-flex items-center gap-1">
              Go to Login <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>
          <div className="grid sm:grid-cols-3 gap-4 text-xs">
            {[
              { role: 'Candidate', email: 'candidate@talentmatch.ai', pass: 'Candidate@1234', desc: 'Pre-loaded resume, scores & matches' },
              { role: 'Recruiter', email: 'recruiter@talentmatch.ai', pass: 'Recruiter@1234', desc: 'Manage 8 active jobs & applicants' },
              { role: 'Administrator', email: 'admin@talentmatch.ai', pass: 'Admin@1234', desc: 'User moderation & audit logs' },
            ].map((acc) => (
              <div key={acc.role} className="rounded-xl bg-slate-50 dark:bg-slate-800/60 p-4 border border-slate-200/70 dark:border-slate-700">
                <p className="font-bold text-slate-900 dark:text-white">{acc.role}</p>
                <p className="mt-1 font-mono text-[11px] text-brand-600 dark:text-brand-400">{acc.email}</p>
                <p className="font-mono text-[11px] text-slate-500 dark:text-slate-400">{acc.pass}</p>
                <p className="mt-2 text-slate-500 dark:text-slate-400">{acc.desc}</p>
              </div>
            ))}
          </div>
        </motion.div>
      </div>
    </section>

    {/* Features */}
    <section className="py-16 border-t border-slate-200/80 dark:border-slate-800 bg-white/60 dark:bg-slate-900/40">
      <div className="max-w-7xl mx-auto px-4 sm:px-6">
        <div className="text-center max-w-2xl mx-auto mb-12">
          <h2 className="text-3xl font-bold text-slate-900 dark:text-white">Built for real hiring workflows</h2>
          <p className="mt-3 text-slate-600 dark:text-slate-400">
            Every endpoint, chart, filter, and form connects live to SQLite via FastAPI — zero mock backends.
          </p>
        </div>
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {FEATURES.map((f) => (
            <div key={f.title} className="card p-6 hover:border-brand-300 dark:hover:border-brand-700 transition">
              <div className="h-11 w-11 rounded-xl bg-brand-50 dark:bg-brand-950/60 text-brand-600 dark:text-brand-400 flex items-center justify-center mb-4">
                <f.icon className="h-5 w-5" />
              </div>
              <h3 className="text-base font-bold text-slate-900 dark:text-white">{f.title}</h3>
              <p className="mt-2 text-sm text-slate-600 dark:text-slate-400 leading-relaxed">{f.description}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  </div>
);
