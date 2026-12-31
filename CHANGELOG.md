# Changelog

All notable changes to TalentMatch AI are documented in this file.

## [1.1.0] - 2026-12-31

### Added
- JobEditPage (`/recruiter/jobs/:id/edit`) and edit shortcuts in Recruiter Dashboard
- Saved Jobs tab in Job Recommendations backed by `GET /api/jobs/saved`
- Target-job selector in Resume Analysis for job-specific scoring & tailoring
- Recruiter cover letter preview, stage filter, resume download, and notes editor
- Admin user search, role filter, inline role selector, and suspend confirmation
- Reusable UI primitives (`Badge`, `Modal`, `ErrorBoundary`), `useDebounce`, `paginate`, CSV formula-injection guard, and password policy/datetime/contact utilities
- Comprehensive Pytest & Vitest unit/integration suites and full engineering documentation

### Fixed
- Scoped private resume access so recruiters can download resumes submitted to their own jobs
- Cleared Vite >500 kB chunk warning via `manualChunks` splitting
- Cleared React Router v7 future flag warnings in runtime and Vitest

## [1.0.0] - 2026-12-31

### Added
- Initial full-stack FastAPI + React + TypeScript + SQLite release with 15 normalized tables, Alembic migrations, zero-localStorage auth, AI analyzer/matcher/assistant, dashboards, tests, Docker, and CI.
