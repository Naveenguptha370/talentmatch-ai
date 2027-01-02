import React from 'react';

export const ProgressBar: React.FC<{ value: number; label?: string }> = ({ value, label }) => {
  const clamped = Math.max(0, Math.min(100, value));
  return (
    <div className="w-full">
      {label && (
        <div className="flex justify-between text-xs mb-1">
          <span className="text-slate-600 dark:text-slate-400">{label}</span>
          <span className="font-semibold">{Math.round(clamped)}%</span>
        </div>
      )}
      <div className="h-2 w-full rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden" role="progressbar" aria-valuenow={clamped} aria-valuemin={0} aria-valuemax={100}>
        <div className="h-full rounded-full bg-brand-600 transition-all duration-300" style={{ width: `${clamped}%` }} />
      </div>
    </div>
  );
};
