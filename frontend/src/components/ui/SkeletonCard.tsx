import React from 'react';

export const SkeletonCard: React.FC = () => (
  <div className="card p-5 animate-pulse space-y-3" aria-hidden="true">
    <div className="h-4 w-1/3 rounded bg-slate-200 dark:bg-slate-800" />
    <div className="h-7 w-1/2 rounded bg-slate-200 dark:bg-slate-800" />
    <div className="h-3 w-2/3 rounded bg-slate-100 dark:bg-slate-800/60" />
  </div>
);
