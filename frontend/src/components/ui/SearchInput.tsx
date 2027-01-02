import React from 'react';
import { Search, X } from 'lucide-react';

export const SearchInput: React.FC<{
  value: string;
  onChange: (next: string) => void;
  placeholder?: string;
}> = ({ value, onChange, placeholder = 'Search...' }) => (
  <div className="relative">
    <Search className="h-4 w-4 text-slate-400 absolute left-3 top-3" />
    <input value={value} onChange={(e) => onChange(e.target.value)} placeholder={placeholder} className="input-field pl-9 pr-8" />
    {value && (
      <button type="button" onClick={() => onChange('')} aria-label="Clear search" className="absolute right-2.5 top-2.5 p-0.5 text-slate-400 hover:text-slate-600">
        <X className="h-4 w-4" />
      </button>
    )}
  </div>
);
