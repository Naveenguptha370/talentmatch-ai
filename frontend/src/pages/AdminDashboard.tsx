import React, { useEffect, useState } from 'react';
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { Activity, Briefcase, FileText, ShieldCheck, Users } from 'lucide-react';
import { adminService, dashboardService } from '../services/platformService';
import { ActivityLogItem, AdminDashboard as AdminDashboardData, Job, User } from '../types';
import { useToast } from '../contexts/ToastContext';
import { extractErrorMessage, formatRelativeTime } from '../utils/format';
import { ErrorBanner, LoadingScreen, StatCard } from '../components/ui/Primitives';

export const AdminDashboard: React.FC = () => {
  const { showToast } = useToast();
  const [stats, setStats] = useState<AdminDashboardData | null>(null);
  const [users, setUsers] = useState<User[]>([]);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [logs, setLogs] = useState<ActivityLogItem[]>([]);
  const [userSearch, setUserSearch] = useState('');
  const [roleFilter, setRoleFilter] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = async () => {
    setLoading(true);
    try {
      const [d, u, j, l] = await Promise.all([
        dashboardService.admin(),
        adminService.users(),
        adminService.jobs(),
        adminService.activityLogs(25),
      ]);
      setStats(d);
      setUsers(u);
      setJobs(j);
      setLogs(l);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const toggleUserActive = async (u: User) => {
    const actionLabel = u.is_active ? 'suspend' : 'activate';
    if (u.is_active && !window.confirm(`Suspend account ${u.email}?`)) return;
    try {
      await adminService.updateUser(u.id, { is_active: !u.is_active });
      showToast(`User ${actionLabel}d.`, 'success');
      load();
    } catch (err) {
      showToast(extractErrorMessage(err), 'error');
    }
  };

  const changeUserRole = async (u: User, role: string) => {
    try {
      await adminService.updateUser(u.id, { role });
      showToast(`Updated ${u.email} role to ${role}.`, 'success');
      load();
    } catch (err) {
      showToast(extractErrorMessage(err), 'error');
    }
  };

  const filteredUsers = users.filter((u) => {
    if (roleFilter && u.role !== roleFilter) return false;
    if (userSearch.trim()) {
      const term = userSearch.toLowerCase();
      return u.full_name.toLowerCase().includes(term) || u.email.toLowerCase().includes(term);
    }
    return true;
  });

  const toggleJobActive = async (j: Job) => {
    try {
      await adminService.moderateJob(j.id, !j.is_active);
      showToast(`Job ${!j.is_active ? 'restored' : 'hidden'}.`, 'info');
      load();
    } catch (err) {
      showToast(extractErrorMessage(err), 'error');
    }
  };

  if (loading) return <LoadingScreen label="Loading admin console..." />;
  if (error || !stats) return <ErrorBanner message={error || 'Unable to load admin stats.'} />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold flex items-center gap-2">
          <ShieldCheck className="h-6 w-6 text-brand-600" /> Administrator Console
        </h1>
        <p className="text-sm text-slate-500 mt-1">Platform metrics, user management, job moderation, and audit logs.</p>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard label="Total Users" value={stats.total_users} icon={Users} hint={`${stats.total_candidates} cand · ${stats.total_recruiters} rec`} accent="indigo" />
        <StatCard label="Active Jobs" value={stats.active_jobs} icon={Briefcase} hint={`${stats.total_jobs} total`} accent="sky" />
        <StatCard label="Resumes Parsed" value={stats.total_resumes} icon={FileText} hint={stats.avg_resume_score ? `Avg est: ${stats.avg_resume_score}` : undefined} accent="emerald" />
        <StatCard label="Applications" value={stats.total_applications} icon={Activity} accent="amber" />
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card p-6">
          <h2 className="text-base font-bold mb-4">Users by Role</h2>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={stats.role_distribution}>
                <XAxis dataKey="role" tick={{ fontSize: 12 }} stroke="#94a3b8" />
                <YAxis allowDecimals={false} tick={{ fontSize: 12 }} stroke="#94a3b8" />
                <Tooltip />
                <Bar dataKey="count" fill="#6366f1" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card p-6">
          <h2 className="text-base font-bold mb-4">Recent Audit Logs</h2>
          <div className="max-h-56 overflow-y-auto divide-y divide-slate-100 dark:divide-slate-800 text-xs">
            {logs.map((lg) => (
              <div key={lg.id} className="py-2 flex items-center justify-between gap-2">
                <div className="min-w-0">
                  <p className="font-semibold text-slate-800 dark:text-slate-200">{lg.action}</p>
                  <p className="text-slate-400 truncate">{lg.user_email || 'system'}</p>
                </div>
                <span className="text-slate-400 shrink-0">{formatRelativeTime(lg.created_at)}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Users Table */}
      <div className="card overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-100 dark:border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <h2 className="text-base font-bold">User Management ({filteredUsers.length})</h2>
          <div className="flex gap-2">
            <input
              value={userSearch}
              onChange={(e) => setUserSearch(e.target.value)}
              placeholder="Search name or email..."
              className="input-field py-1.5 text-xs w-48"
            />
            <select
              value={roleFilter}
              onChange={(e) => setRoleFilter(e.target.value)}
              className="input-field py-1.5 text-xs w-32"
            >
              <option value="">All Roles</option>
              <option value="candidate">Candidate</option>
              <option value="recruiter">Recruiter</option>
              <option value="admin">Admin</option>
            </select>
          </div>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-slate-50 dark:bg-slate-800/60 text-left text-xs uppercase text-slate-500">
              <tr>
                <th className="px-5 py-3">User</th>
                <th className="px-5 py-3">Role</th>
                <th className="px-5 py-3">Status</th>
                <th className="px-5 py-3 text-right">Moderation</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {filteredUsers.map((u) => (
                <tr key={u.id}>
                  <td className="px-5 py-3">
                    <p className="font-semibold">{u.full_name}</p>
                    <p className="text-xs text-slate-500">{u.email}</p>
                  </td>
                  <td className="px-5 py-3">
                    <select
                      value={u.role}
                      onChange={(e) => changeUserRole(u, e.target.value)}
                      className="input-field py-1 px-2 text-xs w-28"
                    >
                      <option value="candidate">Candidate</option>
                      <option value="recruiter">Recruiter</option>
                      <option value="admin">Admin</option>
                    </select>
                  </td>
                  <td className="px-5 py-3">
                    <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${u.is_active ? 'bg-emerald-50 text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-300' : 'bg-rose-50 text-rose-700 dark:bg-rose-950/50 dark:text-rose-300'}`}>
                      {u.is_active ? 'Active' : 'Suspended'}
                    </span>
                  </td>
                  <td className="px-5 py-3 text-right">
                    <button onClick={() => toggleUserActive(u)} className="text-xs font-semibold text-brand-600 hover:underline">
                      {u.is_active ? 'Suspend' : 'Activate'}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Job Moderation */}
      <div className="card overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-100 dark:border-slate-800">
          <h2 className="text-base font-bold">Job Moderation ({jobs.length})</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-slate-50 dark:bg-slate-800/60 text-left text-xs uppercase text-slate-500">
              <tr>
                <th className="px-5 py-3">Title & Company</th>
                <th className="px-5 py-3">Applicants</th>
                <th className="px-5 py-3">Status</th>
                <th className="px-5 py-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {jobs.map((j) => (
                <tr key={j.id}>
                  <td className="px-5 py-3">
                    <p className="font-semibold">{j.title}</p>
                    <p className="text-xs text-slate-500">{j.company} · {j.location}</p>
                  </td>
                  <td className="px-5 py-3 text-xs">{j.application_count}</td>
                  <td className="px-5 py-3">
                    <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${j.is_active ? 'bg-emerald-50 text-emerald-700' : 'bg-slate-200 text-slate-600'}`}>
                      {j.is_active ? 'Visible' : 'Hidden'}
                    </span>
                  </td>
                  <td className="px-5 py-3 text-right">
                    <button onClick={() => toggleJobActive(j)} className="text-xs font-semibold text-brand-600 hover:underline">
                      {j.is_active ? 'Deactivate' : 'Restore'}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
