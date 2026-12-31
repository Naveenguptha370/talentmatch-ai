import { describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { LandingPage } from '../pages/LandingPage';
import { LoginPage } from '../pages/LoginPage';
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

describe('TalentMatch AI Frontend', () => {
  it('renders the landing page with disclaimer and demo accounts', () => {
    render(
      <MemoryRouter>
        <LandingPage />
      </MemoryRouter>
    );
    expect(screen.getByText(/Analyze resumes honestly/i)).toBeInTheDocument();
    expect(screen.getByText(/Zero localStorage Security/i)).toBeInTheDocument();
    expect(screen.getByText(/candidate@talentmatch.ai/i)).toBeInTheDocument();
  });

  it('renders login form with email, password, and demo quick fill buttons', async () => {
    render(
      <MemoryRouter>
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
});
