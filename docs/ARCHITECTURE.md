# Architecture Documentation

## System Overview

TalentMatch AI uses a clean, layered architecture separating the presentation SPA, stateless REST API, NLP/ML engine, and normalized SQLite persistence.

```mermaid
flowchart LR
    U[Browser SPA<br/>React + TypeScript] -->|Bearer Access Token in RAM<br/>HttpOnly Refresh Cookie| API[FastAPI REST API]
    API --> AUTH[Auth & RBAC Middleware<br/>Argon2id + JWT + Rate Limiter]
    API --> SVC[Service Layer]
    SVC --> AI[AI / NLP Engine<br/>PyMuPDF, python-docx, TF-IDF,<br/>Semantic Fallback / SBERT]
    SVC --> ORM[SQLAlchemy 2.0 ORM<br/>Alembic Migrations]
    ORM --> DB[(SQLite Database<br/>15 Normalized Tables)]
    SVC --> FS[(Private Disk Storage<br/>Uploaded PDF/DOCX)]
```

## Zero-`localStorage` Security Model

1. On login or registration, the backend issues:
   - A short-lived JWT **access token** (returned in JSON, stored strictly in JS memory inside `frontend/src/services/api.ts`).
   - A random opaque **refresh token** (stored in SQLite as a **SHA-256 hash** only, delivered via `HttpOnly`, `SameSite=Lax` cookie scoped to `/api/auth`).
2. When the page reloads, `AuthContext` silently calls `POST /api/auth/refresh` which rotates the cookie and restores the in-memory access token.
3. Light/dark theme preferences are persisted in `user_profiles.theme_preference` in SQLite (with `prefers-color-scheme` fallback for guests).
4. Uploaded resumes are saved under `backend/storage/resumes/<uuid>.<ext>` outside any static mount and served strictly through `GET /api/resumes/{id}/download` after ownership/admin checks.

## AI & Matching Pipeline

- **Resume Parser** (`backend/app/ai/parser.py`): Uses PyMuPDF (`pymupdf`) for PDFs and `python-docx` (paragraphs + tables) for DOCX files. Detects sections, extracts contact fields, canonical skills (with alias mapping), education, experience, projects, certifications, and estimated years of experience.
- **Resume Analyzer** (`backend/app/ai/analyzer.py`): Computes heuristic estimates across Skills (25%), Experience (25%), Keywords (18%), Education (12%), Structure (10%), and ATS indicators (10%). Always attaches an explicit disclaimer that scores are estimates, not guarantees of ATS performance.
- **Hybrid Job Matcher** (`backend/app/ai/matcher.py`): Combines Weighted Skill Overlap (40%), TF-IDF Cosine Similarity (25%), Semantic Similarity (20% — Sentence-Transformers if enabled & installed, deterministic character n-gram TF-IDF fallback otherwise), and Experience Fit (15%).
- **Improvement Assistant** (`backend/app/ai/assistant.py`): Produces non-fabricating recommendations grounded in parsed resume data, with optional OpenAI refinement when `OPENAI_API_KEY` is configured.
