import React from 'react';
import { Link } from 'react-router-dom';
import { Compass } from 'lucide-react';

export const NotFoundPage: React.FC = () => (
  <div className="min-h-[70vh] flex flex-col items-center justify-center px-4 text-center">
    <div className="h-14 w-14 rounded-2xl bg-brand-50 dark:bg-brand-950/60 text-brand-600 flex items-center justify-center mb-4">
      <Compass className="h-7 w-7" />
    </div>
    <h1 className="text-4xl font-extrabold text-slate-900 dark:text-white">404</h1>
    <p className="mt-2 text-base text-slate-600 dark:text-slate-400">
      The page you are looking for doesn&apos;t exist or was moved.
    </p>
    <Link to="/" className="btn-primary mt-6">
      Return Home
    </Link>
  </div>
);
