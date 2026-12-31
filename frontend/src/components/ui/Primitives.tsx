import React from 'react';
import { LucideIcon } from 'lucide-react';

interface StatCardProps {
  label: string;
  value: string | number;
  icon: LucideIcon;
  hint?: string;
  accent?: 'indigo' | 'emerald' | 'amber' | 'rose' | 'sky';
}

const ACCENT_MAP = {
  indigo: 'bg-brand-50 text-brand-600 dark:bg-brand-950/60 dark:text-brand-400',
  emerald: 'bg-emerald-50 text-emerald-600 dark:bg-emerald-950/60 dark:text-emerald-400',
  amber: 'bg-amber-50 text-amber-600 dark:bg-amber-950/60 dark:text-amber-400',
  rose: 'bg-rose-50 text-rose-600 dark:bg-rose-950/60 dark:text-rose-400',
  sky: 'bg-sky-50 text-sky-600 dark:bg-sky-950/60 dark:text-sky-400',
};

export const StatCard: React.FC<StatCardProps> = ({ label, value, icon: Icon, hint, accent = 'indigo' }) => (
  <div className="card p-5 flex items-start justify-between gap-3">
    <div>
      <p className="text-xs font-medium uppercase tracking-wider text-slate-500 dark:text-slate-400">{label}</p>
      <p className="mt-2 text-2xl font-bold text-slate-900 dark:text-white">{value}</p>
      {hint && <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">{hint}</p>}
    </div>
    <div className={`p-2.5 rounded-xl shrink-0 ${ACCENT_MAP[accent]}`}>
      <Icon className="h-5 w-5" />
    </div>
  </div>
);

export const EmptyState: React.FC<{
  icon: LucideIcon;
  title: string;
  description: string;
  action?: React.ReactNode;
}> = ({ icon: Icon, title, description, action }) => (
  <div className="card p-10 flex flex-col items-center justify-center text-center">
    <div className="p-3.5 rounded-2xl bg-slate-100 dark:bg-slate-800 text-slate-500 dark:text-slate-400 mb-4">
      <Icon className="h-7 w-7" />
    </div>
    <h3 className="text-base font-semibold text-slate-900 dark:text-white">{title}</h3>
    <p className="mt-1.5 text-sm text-slate-500 dark:text-slate-400 max-w-md">{description}</p>
    {action && <div className="mt-5">{action}</div>}
  </div>
);

export const LoadingScreen: React.FC<{ label?: string }> = ({ label = 'Loading workspace...' }) => (
  <div className="min-h-[320px] flex flex-col items-center justify-center gap-3 text-slate-500 dark:text-slate-400">
    <div className="h-8 w-8 rounded-full border-2 border-brand-600 border-t-transparent animate-spin" />
    <p className="text-sm font-medium">{label}</p>
  </div>
);

export const ErrorBanner: React.FC<{ message: string }> = ({ message }) => (
  <div className="rounded-xl border border-rose-200 dark:border-rose-900 bg-rose-50 dark:bg-rose-950/40 px-4 py-3 text-sm text-rose-700 dark:text-rose-300">
    {message}
  </div>
);
