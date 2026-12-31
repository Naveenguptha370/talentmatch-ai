import React, { useState } from 'react';
import { Save } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import { useToast } from '../contexts/ToastContext';
import { authService } from '../services/authService';
import { extractErrorMessage } from '../utils/format';

export const ProfileSettingsPage: React.FC = () => {
  const { user, setUserDirect } = useAuth();
  const { showToast } = useToast();

  const [fullName, setFullName] = useState(user?.full_name || '');
  const [headline, setHeadline] = useState(user?.profile?.headline || '');
  const [bio, setBio] = useState(user?.profile?.bio || '');
  const [phone, setPhone] = useState(user?.profile?.phone || '');
  const [location, setLocation] = useState(user?.profile?.location || '');
  const [linkedinUrl, setLinkedinUrl] = useState(user?.profile?.linkedin_url || '');
  const [githubUrl, setGithubUrl] = useState(user?.profile?.github_url || '');
  const [yearsExp, setYearsExp] = useState(String(user?.profile?.years_experience ?? 0));
  const [companyName, setCompanyName] = useState(user?.recruiter_record?.company_name || '');
  const [companyWebsite, setCompanyWebsite] = useState(user?.recruiter_record?.company_website || '');
  const [saving, setSaving] = useState(false);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      const updated = await authService.updateProfile({
        full_name: fullName.trim(),
        headline: headline.trim() || null,
        bio: bio.trim() || null,
        phone: phone.trim() || null,
        location: location.trim() || null,
        linkedin_url: linkedinUrl.trim() || null,
        github_url: githubUrl.trim() || null,
        years_experience: Number(yearsExp) || 0,
        company_name: user?.role === 'recruiter' ? companyName.trim() : undefined,
        company_website: user?.role === 'recruiter' ? companyWebsite.trim() : undefined,
      });
      setUserDirect(updated);
      showToast('Profile saved to SQLite database.', 'success');
    } catch (err) {
      showToast(extractErrorMessage(err), 'error');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="max-w-3xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Profile Settings</h1>
        <p className="text-sm text-slate-500 mt-1">Manage your account info, links, and career preferences.</p>
      </div>

      <form onSubmit={handleSave} className="card p-6 sm:p-8 space-y-5">
        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold mb-1.5">Full name</label>
            <input value={fullName} onChange={(e) => setFullName(e.target.value)} className="input-field" required />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">Email (read-only)</label>
            <input value={user?.email || ''} disabled className="input-field opacity-60 cursor-not-allowed" />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">Headline</label>
            <input value={headline} onChange={(e) => setHeadline(e.target.value)} placeholder="e.g. Full-Stack Engineer" className="input-field" />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">Location</label>
            <input value={location} onChange={(e) => setLocation(e.target.value)} placeholder="City, Country" className="input-field" />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">Phone</label>
            <input value={phone} onChange={(e) => setPhone(e.target.value)} className="input-field" />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">Years of experience</label>
            <input type="number" min={0} max={50} step={0.5} value={yearsExp} onChange={(e) => setYearsExp(e.target.value)} className="input-field" />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">LinkedIn URL</label>
            <input value={linkedinUrl} onChange={(e) => setLinkedinUrl(e.target.value)} className="input-field" />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">GitHub URL</label>
            <input value={githubUrl} onChange={(e) => setGithubUrl(e.target.value)} className="input-field" />
          </div>
        </div>

        <div>
          <label className="block text-xs font-semibold mb-1.5">Bio</label>
          <textarea rows={3} value={bio} onChange={(e) => setBio(e.target.value)} className="input-field" />
        </div>

        {user?.role === 'recruiter' && (
          <div className="pt-4 border-t border-slate-100 dark:border-slate-800 grid sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold mb-1.5">Company Name</label>
              <input value={companyName} onChange={(e) => setCompanyName(e.target.value)} className="input-field" />
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1.5">Company Website</label>
              <input value={companyWebsite} onChange={(e) => setCompanyWebsite(e.target.value)} className="input-field" />
            </div>
          </div>
        )}

        <div className="flex justify-end">
          <button type="submit" disabled={saving} className="btn-primary">
            <Save className="h-4 w-4" />
            {saving ? 'Saving...' : 'Save Changes'}
          </button>
        </div>
      </form>
    </div>
  );
};
