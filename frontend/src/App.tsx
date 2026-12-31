import React from 'react';
import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import { ThemeProvider } from './contexts/ThemeContext';
import { ToastProvider } from './contexts/ToastContext';
import { PublicLayout } from './layouts/PublicLayout';
import { AppLayout } from './layouts/AppLayout';
import { ProtectedRoute, RoleRoute } from './components/guards/RouteGuards';
import { LandingPage } from './pages/LandingPage';
import { LoginPage } from './pages/LoginPage';
import { RegisterPage } from './pages/RegisterPage';
import { ForgotPasswordPage, ResetPasswordPage } from './pages/PasswordPages';
import { CandidateDashboard } from './pages/CandidateDashboard';
import { ResumeUploadPage } from './pages/ResumeUploadPage';
import { ResumeAnalysisPage } from './pages/ResumeAnalysisPage';
import { JobRecommendationsPage } from './pages/JobRecommendationsPage';
import { JobDetailsPage } from './pages/JobDetailsPage';
import { ApplicationTrackingPage } from './pages/ApplicationTrackingPage';
import { ProfileSettingsPage } from './pages/ProfileSettingsPage';
import { RecruiterDashboard } from './pages/RecruiterDashboard';
import { JobCreationPage } from './pages/JobCreationPage';
import { JobEditPage } from './pages/JobEditPage';
import { CandidateManagementPage } from './pages/CandidateManagementPage';
import { AdminDashboard } from './pages/AdminDashboard';
import { NotFoundPage } from './pages/NotFoundPage';

export const App: React.FC = () => (
  <BrowserRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
    <ToastProvider>
      <AuthProvider>
        <ThemeProvider>
          <Routes>
            <Route element={<PublicLayout />}>
              <Route path="/" element={<LandingPage />} />
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />
              <Route path="/forgot-password" element={<ForgotPasswordPage />} />
              <Route path="/reset-password" element={<ResetPasswordPage />} />
            </Route>

            <Route
              element={
                <ProtectedRoute>
                  <AppLayout />
                </ProtectedRoute>
              }
            >
              <Route path="/dashboard" element={<CandidateDashboard />} />
              <Route path="/resumes/upload" element={<ResumeUploadPage />} />
              <Route path="/resumes/:id" element={<ResumeAnalysisPage />} />
              <Route path="/jobs" element={<JobRecommendationsPage />} />
              <Route path="/jobs/:id" element={<JobDetailsPage />} />
              <Route path="/applications" element={<ApplicationTrackingPage />} />
              <Route path="/profile" element={<ProfileSettingsPage />} />

              <Route
                path="/recruiter/dashboard"
                element={
                  <RoleRoute roles={['recruiter', 'admin']}>
                    <RecruiterDashboard />
                  </RoleRoute>
                }
              />
              <Route
                path="/recruiter/jobs/new"
                element={
                  <RoleRoute roles={['recruiter', 'admin']}>
                    <JobCreationPage />
                  </RoleRoute>
                }
              />
              <Route
                path="/recruiter/jobs/:id/edit"
                element={
                  <RoleRoute roles={['recruiter', 'admin']}>
                    <JobEditPage />
                  </RoleRoute>
                }
              />
              <Route
                path="/recruiter/candidates"
                element={
                  <RoleRoute roles={['recruiter', 'admin']}>
                    <CandidateManagementPage />
                  </RoleRoute>
                }
              />

              <Route
                path="/admin"
                element={
                  <RoleRoute roles={['admin']}>
                    <AdminDashboard />
                  </RoleRoute>
                }
              />
            </Route>

            <Route path="*" element={<NotFoundPage />} />
          </Routes>
        </ThemeProvider>
      </AuthProvider>
    </ToastProvider>
  </BrowserRouter>
);

export default App;
