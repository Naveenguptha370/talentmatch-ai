import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { authService } from '../services/authService';
import { extractErrorMessage } from '../utils/format';
import { ErrorBanner } from '../components/ui/Primitives';

export const ForgotPasswordPage: React.FC = () => {
  const [email, setEmail] = useState('');
  const [message, setMessage] = useState('');
  const [devToken, setDevToken] = useState<string | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setMessage('');
    setLoading(true);
    try {
      const res = await authService.forgotPassword(email.trim());
      setMessage(res.message);
      setDevToken(res.dev_reset_token || null);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-[calc(100vh-10rem)] flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-md card p-8 space-y-4">
        <h1 className="text-2xl font-bold">Reset your password</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Enter your email to generate a secure password reset token.
        </p>
        {error && <ErrorBanner message={error} />}
        {message && (
          <div className="rounded-xl border border-emerald-200 dark:border-emerald-800 bg-emerald-50 dark:bg-emerald-950/40 p-3.5 text-sm text-emerald-700 dark:text-emerald-300 space-y-2">
            <p>{message}</p>
            {devToken && (
              <div className="text-xs">
                <p className="font-semibold">Development Reset Token:</p>
                <p className="font-mono break-all mt-1 select-all">{devToken}</p>
                <Link to={`/reset-password?token=${encodeURIComponent(devToken)}`} className="inline-block mt-2 underline font-semibold">
                  Proceed to Reset Password →
                </Link>
              </div>
            )}
          </div>
        )}
        <form onSubmit={handleSubmit} className="space-y-4">
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="you@example.com"
            className="input-field"
            required
          />
          <button type="submit" disabled={loading} className="btn-primary w-full">
            {loading ? 'Sending...' : 'Send Reset Token'}
          </button>
        </form>
        <p className="text-center text-sm text-slate-500">
          <Link to="/login" className="text-brand-600 hover:text-brand-700 font-medium">
            Back to Sign In
          </Link>
        </p>
      </div>
    </div>
  );
};

export const ResetPasswordPage: React.FC = () => {
  const params = new URLSearchParams(window.location.search);
  const [token, setToken] = useState(params.get('token') || '');
  const [password, setPassword] = useState('');
  const [done, setDone] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await authService.resetPassword(token.trim(), password);
      setDone(true);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-[calc(100vh-10rem)] flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-md card p-8 space-y-4">
        <h1 className="text-2xl font-bold">Set a new password</h1>
        {error && <ErrorBanner message={error} />}
        {done ? (
          <div className="space-y-4">
            <p className="text-sm text-emerald-600 dark:text-emerald-400">
              Password updated! All previous refresh sessions were revoked for safety.
            </p>
            <Link to="/login" className="btn-primary w-full">
              Sign In
            </Link>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="space-y-4">
            <input
              value={token}
              onChange={(e) => setToken(e.target.value)}
              placeholder="Reset token"
              className="input-field font-mono text-xs"
              required
            />
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="New password (8+ chars, letters & numbers)"
              className="input-field"
              required
            />
            <button type="submit" disabled={loading} className="btn-primary w-full">
              {loading ? 'Updating...' : 'Update Password'}
            </button>
          </form>
        )}
      </div>
    </div>
  );
};
