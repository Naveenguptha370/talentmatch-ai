import React from 'react';
import { motion } from 'framer-motion';
import { scoreStrokeColor } from '../../utils/format';

interface ScoreGaugeProps {
  score: number;
  label?: string;
  size?: number;
  subtitle?: string;
}

export const ScoreGauge: React.FC<ScoreGaugeProps> = ({ score, label, size = 128, subtitle }) => {
  const clamped = Math.max(0, Math.min(100, score));
  const strokeWidth = 10;
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const dashOffset = circumference - (clamped / 100) * circumference;
  const color = scoreStrokeColor(clamped);

  return (
    <div className="flex flex-col items-center">
      <div className="relative" style={{ width: size, height: size }}>
        <svg width={size} height={size} className="-rotate-90">
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="none"
            stroke="currentColor"
            strokeWidth={strokeWidth}
            className="text-slate-100 dark:text-slate-800"
          />
          <motion.circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="none"
            stroke={color}
            strokeWidth={strokeWidth}
            strokeLinecap="round"
            strokeDasharray={circumference}
            initial={{ strokeDashoffset: circumference }}
            animate={{ strokeDashoffset: dashOffset }}
            transition={{ duration: 0.9, ease: 'easeOut' }}
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-2xl font-bold text-slate-900 dark:text-white">{Math.round(clamped)}</span>
          <span className="text-[11px] font-medium text-slate-400 uppercase tracking-wide">/ 100</span>
        </div>
      </div>
      {label && <p className="mt-2 text-sm font-semibold text-slate-800 dark:text-slate-200">{label}</p>}
      {subtitle && <p className="text-xs text-slate-500 dark:text-slate-400">{subtitle}</p>}
    </div>
  );
};
