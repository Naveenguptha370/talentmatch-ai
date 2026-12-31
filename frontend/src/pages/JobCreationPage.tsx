import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { PlusCircle } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import { useToast } from '../contexts/ToastContext';
import { jobService } from '../services/jobService';
import { extractErrorMessage } from '../utils/format';
import { ErrorBanner } from '../components/ui/Primitives';

export const JobCreationPage: React.FC = () => {
  const { user } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();

  const [title, setTitle] = useState('');
  const [company, setCompany] = useState(user?.recruiter_record?.company_name || '');
  const [location, setLocation] = useState('');
  const [isRemote, setIsRemote] = useState(false);
  const [empType, setEmpType] = useState('full-time');
  const [expMin, setExpMin] = useState('1');
  const [expMax, setExpMax] = useState('5');
  const [salMin, setSalMin] = useState('');
  const [salMax, setSalMax] = useState('');
  const [skillsText, setSkillsText] = useState('');
  const [description, setDescription] = useState('');
  const [requirements, setRequirements] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    const skills = skillsText
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean)
      .map((skill_name, i) => ({ skill_name, is_required: i < 5, weight: i < 3 ? 1.3 : 1.0 }));

    setSubmitting(true);
    try {
      const created = await jobService.create({
        title: title.trim(),
        company: company.trim(),
        location: location.trim(),
        is_remote: isRemote,
        employment_type: empType,
        experience_min: Number(expMin) || 0,
        experience_max: Number(expMax) || 5,
        salary_min: salMin ? Number(salMin) : null,
        salary_max: salMax ? Number(salMax) : null,
        description: description.trim(),
        requirements: requirements.trim() || null,
        skills,
      });
      showToast(`Published '${created.title}'!`, 'success');
      navigate(`/jobs/${created.id}`);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="max-w-3xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Post a New Job Listing</h1>
        <p className="text-sm text-slate-500 mt-1">Structured skills help the hybrid AI matcher rank candidates accurately.</p>
      </div>
      {error && <ErrorBanner message={error} />}
      <form onSubmit={handleSubmit} className="card p-6 sm:p-8 space-y-4">
        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold mb-1.5">Job Title</label>
            <input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Senior Backend Engineer" className="input-field" required />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">Company</label>
            <input value={company} onChange={(e) => setCompany(e.target.value)} className="input-field" required />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">Location</label>
            <input value={location} onChange={(e) => setLocation(e.target.value)} placeholder="San Francisco, CA / Remote" className="input-field" required />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">Employment Type</label>
            <select value={empType} onChange={(e) => setEmpType(e.target.value)} className="input-field">
              <option value="full-time">Full-time</option>
              <option value="part-time">Part-time</option>
              <option value="contract">Contract</option>
              <option value="internship">Internship</option>
              <option value="remote">Remote</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">Experience Min (yrs)</label>
            <input type="number" min={0} value={expMin} onChange={(e) => setExpMin(e.target.value)} className="input-field" />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">Experience Max (yrs)</label>
            <input type="number" min={0} value={expMax} onChange={(e) => setExpMax(e.target.value)} className="input-field" />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">Salary Min (USD)</label>
            <input type="number" min={0} value={salMin} onChange={(e) => setSalMin(e.target.value)} placeholder="120000" className="input-field" />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">Salary Max (USD)</label>
            <input type="number" min={0} value={salMax} onChange={(e) => setSalMax(e.target.value)} placeholder="160000" className="input-field" />
          </div>
        </div>

        <label className="inline-flex items-center gap-2 text-sm">
          <input type="checkbox" checked={isRemote} onChange={(e) => setIsRemote(e.target.checked)} className="rounded border-slate-300" />
          Remote-friendly position
        </label>

        <div>
          <label className="block text-xs font-semibold mb-1.5">Required Skills (comma-separated)</label>
          <input
            value={skillsText}
            onChange={(e) => setSkillsText(e.target.value)}
            placeholder="Python, FastAPI, React, TypeScript, SQL, Docker"
            className="input-field"
          />
        </div>

        <div>
          <label className="block text-xs font-semibold mb-1.5">Job Description</label>
          <textarea rows={5} value={description} onChange={(e) => setDescription(e.target.value)} className="input-field" required />
        </div>

        <div>
          <label className="block text-xs font-semibold mb-1.5">Requirements (optional)</label>
          <textarea rows={3} value={requirements} onChange={(e) => setRequirements(e.target.value)} className="input-field" />
        </div>

        <div className="flex justify-end">
          <button type="submit" disabled={submitting} className="btn-primary">
            <PlusCircle className="h-4 w-4" />
            {submitting ? 'Publishing...' : 'Publish Job Listing'}
          </button>
        </div>
      </form>
    </div>
  );
};
