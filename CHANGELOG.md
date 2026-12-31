# Changelog

All notable changes to TalentMatch AI are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-31

### Added
- Full-stack FastAPI + React + TypeScript + SQLite architecture
- Normalized 15-table SQLite schema with SQLAlchemy ORM and Alembic migrations
- Argon2id password hashing, JWT access tokens (in-memory), HttpOnly refresh cookie rotation, password reset flow, and RBAC (`candidate`, `recruiter`, `admin`)
- Private PDF/DOCX resume upload with magic-byte validation, size limits, and PyMuPDF/python-docx parsing
- AI Resume Analyzer producing multi-dimensional heuristic scores (overall, skills, experience, education, keyword, ATS indicators) with clear non-guarantee disclaimer
- Hybrid Job Matching Engine combining TF-IDF cosine similarity, optional Sentence-Transformers embeddings, weighted skill overlap, and experience relevance
- AI Resume Improvement Assistant with strict non-fabrication guarantees and optional LLM adapter
- Job Management System for recruiters with full CRUD, applicant review, shortlisting, and status tracking
- Candidate, Recruiter, and Admin dashboards with interactive Recharts visualizations
- In-app Notification Center and Activity Logs
- Automated Pytest, Vitest, and Playwright test suites
- GitHub Actions CI pipeline and Docker deployment configuration
