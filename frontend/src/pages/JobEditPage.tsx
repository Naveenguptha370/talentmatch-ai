import React, { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft, Save } from 'lucide-react';
import { useToast } from '../contexts/ToastContext';
import { jobService } from '../services/jobService';
import { extractErrorMessage } from '../utils/format';
import { ErrorBanner, LoadingScreen } from '../components/ui/Primitives';

export const JobEditPage: React.FC = () => {
  const { id } = useParams();
  const jobId = Number(id);
  const { showToast } = useToast();
  const navigate = useNavigate();

  const [title, setTitle] = useState('');
  const [company, setCompany] = useState('');
  const [location, setLocation] = useState('');
  const [isRemote, setIsRemote] = useState(false);
  const [isActive, setIsActive] = useState(true);
  const [empType, setEmpType] = useState('full-time');
  const [expMin, setExpMin] = useState('0');
  const [expMax, setExpMax] = useState('5');
  const [salMin, setSalMin] = useState('');
  const [salMax, setSalMax] = useState('');
  const [skillsText, setSkillsText] = useState('');
  const [description, setDescription] = useState('');
  const [requirements, setRequirements] = useState('');
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!jobId) return;
    jobService
      .get(jobId)
      .then((j) => {
        setTitle(j.title);
        setCompany(j.company);
        setLocation(j.location);
        setIsRemote(j.is_remote);
        setIsActive(j.is_active);
        setEmpType(j.employment_type);
        setExpMin(String(j.experience_min));
        setExpMax(String(j.experience_max));
        setSalMin(j.salary_min != null ? String(j.salary_min) : '');
        setSalMax(j.salary_max != null ? String(j.salary_max) : '');
        setSkillsText(j.skills.map((s) => s.skill_name).join(', '));
        setDescription(j.description);
        setRequirements(j.requirements || '');
      })
      .catch((err) => setError(extractErrorMessage(err)))
      .finally(() => setLoading(false));
  }, [jobId]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    const skills = skillsText
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean)
      .map((skill_name, i) => ({ skill_name, is_required: i < 5, weight: i < 3 ? 1.3 : 1.0 }));

    setSaving(true);
    try {
      await jobService.update(jobId, {
        title: title.trim(),
        company: company.trim(),
        location: location.trim(),
        is_remote: isRemote,
        is_active: isActive,
        employment_type: empType,
        experience_min: Number(expMin) || 0,
        experience_max: Number(expMax) || 5,
        salary_min: salMin ? Number(salMin) : null,
        salary_max: salMax ? Number(salMax) : null,
        description: description.trim(),
        requirements: requirements.trim() || null,
        skills,
      });
      showToast('Job listing updated.', 'success');
      navigate('/recruiter/dashboard');
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <LoadingScreen label="Loading job listing..." />;

  return (
    <div className="max-w-3xl space-y-6">
      <div>
        <Link to="/recruiter/dashboard" className="text-xs font-medium text-brand-600 hover:underline inline-flex items-center gap-1 mb-1">
          <ArrowLeft className="h-3.5 w-3.5" /> Back to Recruiter Dashboard
        </Link>
        <h1 className="text-2xl font-bold">Edit Job Listing</h1>
        <p className="text-sm text-slate-500 mt-1">Update role details, required skills, compensation, or open/closed status.</p>
      </div>
      {error && <ErrorBanner message={error} />}
      <form onSubmit={handleSubmit} className="card p-6 sm:p-8 space-y-4">
        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold mb-1.5">Job Title</label>
            <input value={title} onChange={(e) => setTitle(e.target.value)} className="input-field" required />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">Company</label>
            <input value={company} onChange={(e) => setCompany(e.target.value)} className="input-field" required />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">Location</label>
            <input value={location} onChange={(e) => setLocation(e.target.value)} className="input-field" required />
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
            <input type="number" min={0} value={salMin} onChange={(e) => setSalMin(e.target.value)} className="input-field" />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">Salary Max (USD)</label>
            <input type="number" min={0} value={salMax} onChange={(e) => setSalMax(e.target.value)} className="input-field" />
          </div>
        </div>

        <div className="flex flex-wrap gap-6">
          <label className="inline-flex items-center gap-2 text-sm">
            <input type="checkbox" checked={isRemote} onChange={(e) => setIsRemote(e.target.checked)} className="rounded border-slate-300" />
            Remote-friendly
          </label>
          <label className="inline-flex items-center gap-2 text-sm">
            <input type="checkbox" checked={isActive} onChange={(e) => setIsActive(e.target.checked)} className="rounded border-slate-300" />
            Active / Accepting applications
          </label>
        </div>

        <div>
          <label className="block text-xs font-semibold mb-1.5">Required Skills (comma-separated)</label>
          <input value={skillsText} onChange={(e) => setSkillsText(e.target.value)} className="input-field" />
        </div>

        <div>
          <label className="block text-xs font-semibold mb-1.5">Job Description</label>
          <textarea rows={5} value={description} onChange={(e) => setDescription(e.target.value)} className="input-field" required />
        </div>

        <div>
          <label className="block text-xs font-semibold mb-1.5">Requirements (optional)</label>
          <textarea rows={3} value={requirements} onChange={(e) => setRequirements(e.target.value)} className="input-field" />
        </div>

        <div className="flex justify-end gap-2">
          <Link to="/recruiter/dashboard" className="btn-secondary">Cancel</Link>
          <button type="submit" disabled={saving} className="btn-primary">
            <Save className="h-4 w-4" />
            {saving ? 'Saving...' : 'Save Changes'}
          </button>
        </div>
      </form>
    </div>
  );
};
