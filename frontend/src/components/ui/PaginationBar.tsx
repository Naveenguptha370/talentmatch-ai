import React from 'react';

export const PaginationBar: React.FC<{
  page: number;
  totalPages: number;
  onChange: (next: number) => void;
}> = ({ page, totalPages, onChange }) => {
  if (totalPages <= 1) return null;
  return (
    <div className="flex items-center justify-between pt-3 text-xs">
      <span className="text-slate-500">Page {page} of {totalPages}</span>
      <div className="flex gap-2">
        <button type="button" disabled={page <= 1} onClick={() => onChange(page - 1)} className="btn-secondary py-1 px-2.5 text-xs">Previous</button>
        <button type="button" disabled={page >= totalPages} onClick={() => onChange(page + 1)} className="btn-secondary py-1 px-2.5 text-xs">Next</button>
      </div>
    </div>
  );
};
