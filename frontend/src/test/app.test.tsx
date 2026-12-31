import { describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { LandingPage } from '../pages/LandingPage';
import { LoginPage } from '../pages/LoginPage';
import { NotFoundPage } from '../pages/NotFoundPage';
import { ToastProvider } from '../contexts/ToastContext';
import { AuthProvider } from '../contexts/AuthContext';

vi.mock('../services/authService', () => ({
  authService: {
    refresh: vi.fn().mockRejectedValue(new Error('No session')),
    login: vi.fn(),
    register: vi.fn(),
    logout: vi.fn(),
    me: vi.fn(),
    updateProfile: vi.fn(),
  },
}));

const ROUTER_FUTURE = { v7_startTransition: true, v7_relativeSplatPath: true };

describe('TalentMatch AI Frontend', () => {
  it('renders the landing page with disclaimer and demo accounts', () => {
    render(
      <MemoryRouter future={ROUTER_FUTURE}>
        <LandingPage />
      </MemoryRouter>
    );
    expect(screen.getByText(/Analyze resumes honestly/i)).toBeInTheDocument();
    expect(screen.getByText(/Zero localStorage Security/i)).toBeInTheDocument();
    expect(screen.getByText(/candidate@talentmatch.ai/i)).toBeInTheDocument();
  });

  it('renders login form with email, password, and demo quick fill buttons', async () => {
    render(
      <MemoryRouter future={ROUTER_FUTURE}>
        <ToastProvider>
          <AuthProvider>
            <LoginPage />
          </AuthProvider>
        </ToastProvider>
      </MemoryRouter>
    );
    expect(await screen.findByText(/Sign in to TalentMatch AI/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/Email address/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/Password/i)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Candidate/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Recruiter/i })).toBeInTheDocument();
  });

  it('renders 404 page with home navigation link', () => {
    render(
      <MemoryRouter future={ROUTER_FUTURE}>
        <NotFoundPage />
      </MemoryRouter>
    );
    expect(screen.getByText('404')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /Return Home/i })).toBeInTheDocument();
  });
});
