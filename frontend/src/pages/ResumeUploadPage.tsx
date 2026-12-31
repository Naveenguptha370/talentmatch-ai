import React, { useEffect, useRef, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { CheckCircle2, FileText, Star, Trash2, UploadCloud } from 'lucide-react';
import { resumeService } from '../services/resumeService';
import { ResumeSummary } from '../types';
import { useToast } from '../contexts/ToastContext';
import { extractErrorMessage, formatDate, formatFileSize, scoreColorClass } from '../utils/format';
import { ErrorBanner, LoadingScreen } from '../components/ui/Primitives';

export const ResumeUploadPage: React.FC = () => {
  const { showToast } = useToast();
  const navigate = useNavigate();
  const inputRef = useRef<HTMLInputElement>(null);

  const [resumes, setResumes] = useState<ResumeSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [dragging, setDragging] = useState(false);
  const [error, setError] = useState('');

  const load = () => {
    setLoading(true);
    resumeService
      .list()
      .then(setResumes)
      .catch((err) => setError(extractErrorMessage(err)))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleFile = async (file: File) => {
    setError('');
    const lower = file.name.toLowerCase();
    if (!lower.endsWith('.pdf') && !lower.endsWith('.docx')) {
      setError('Only PDF (.pdf) and DOCX (.docx) files are accepted.');
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      setError('File exceeds the 5 MB limit.');
      return;
    }
    setUploading(true);
    try {
      const created = await resumeService.upload(file);
      showToast(`Parsed & analyzed '${created.original_filename}'!`, 'success');
      navigate(`/resumes/${created.id}`);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (id: number, name: string) => {
    if (!window.confirm(`Delete '${name}'? This cannot be undone.`)) return;
    try {
      await resumeService.remove(id);
      showToast('Resume removed.', 'info');
      load();
    } catch (err) {
      showToast(extractErrorMessage(err), 'error');
    }
  };

  const handleSetPrimary = async (id: number) => {
    try {
      await resumeService.setPrimary(id);
      showToast('Primary resume updated.', 'success');
      load();
    } catch (err) {
      showToast(extractErrorMessage(err), 'error');
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Resume Upload & Library</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
          Uploaded files are validated (magic bytes + size limit), parsed with PyMuPDF / python-docx, and stored privately outside the public web root.
        </p>
      </div>

      {error && <ErrorBanner message={error} />}

      {/* Dropzone */}
      <div
        onDragOver={(e) => {
          e.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragging(false);
          const f = e.dataTransfer.files?.[0];
          if (f) handleFile(f);
        }}
        onClick={() => inputRef.current?.click()}
        className={`card p-10 border-2 border-dashed cursor-pointer text-center transition ${
          dragging
            ? 'border-brand-500 bg-brand-50/50 dark:bg-brand-950/30'
            : 'border-slate-300 dark:border-slate-700 hover:border-brand-400'
        }`}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".pdf,.docx"
          className="hidden"
          onChange={(e) => {
            const f = e.target.files?.[0];
            if (f) handleFile(f);
          }}
        />
        <div className="inline-flex h-14 w-14 rounded-2xl bg-brand-50 dark:bg-brand-950/60 text-brand-600 dark:text-brand-400 items-center justify-center mb-4">
          <UploadCloud className="h-7 w-7" />
        </div>
        <h2 className="text-base font-bold text-slate-900 dark:text-white">
          {uploading ? 'Parsing & analyzing resume...' : 'Click to browse or drag & drop your resume'}
        </h2>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          Accepts PDF or DOCX up to 5 MB · Automatically runs NLP skill extraction & scoring
        </p>
      </div>

      {/* Existing Resumes */}
      <div>
        <h2 className="text-base font-bold mb-3">Your Resumes ({resumes.length})</h2>
        {loading ? (
          <LoadingScreen label="Loading resumes..." />
        ) : resumes.length === 0 ? (
          <div className="card p-8 text-center text-sm text-slate-500">
            No resumes uploaded yet. Upload your first PDF or DOCX above.
          </div>
        ) : (
          <div className="grid md:grid-cols-2 gap-4">
            {resumes.map((r) => (
              <div key={r.id} className="card p-5 flex flex-col justify-between gap-4">
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-start gap-3 min-w-0">
                    <div className="p-2.5 rounded-xl bg-slate-100 dark:bg-slate-800 text-brand-600 dark:text-brand-400 shrink-0">
                      <FileText className="h-5 w-5" />
                    </div>
                    <div className="min-w-0">
                      <div className="flex items-center gap-2">
                        <p className="text-sm font-bold text-slate-900 dark:text-white truncate">{r.original_filename}</p>
                        {r.is_primary && (
                          <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300 px-2 py-0.5 text-[10px] font-semibold">
                            <CheckCircle2 className="h-3 w-3" /> Primary
                          </span>
                        )}
                      </div>
                      <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                        {r.file_type.toUpperCase()} · {formatFileSize(r.file_size_bytes)} · {r.skill_count} skills · {formatDate(r.created_at)}
                      </p>
                    </div>
                  </div>
                  {r.overall_score != null && (
                    <div className="text-right shrink-0">
                      <p className={`text-lg font-bold ${scoreColorClass(r.overall_score)}`}>{r.overall_score}</p>
                      <p className="text-[10px] uppercase text-slate-400">score</p>
                    </div>
                  )}
                </div>

                <div className="flex flex-wrap items-center gap-2 pt-3 border-t border-slate-100 dark:border-slate-800">
                  <Link to={`/resumes/${r.id}`} className="btn-primary py-1.5 px-3 text-xs">
                    Open AI Analysis
                  </Link>
                  {!r.is_primary && (
                    <button onClick={() => handleSetPrimary(r.id)} className="btn-secondary py-1.5 px-3 text-xs">
                      <Star className="h-3.5 w-3.5" /> Set Primary
                    </button>
                  )}
                  <button
                    onClick={() => handleDelete(r.id, r.original_filename)}
                    className="ml-auto p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-950/40"
                    aria-label="Delete resume"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
