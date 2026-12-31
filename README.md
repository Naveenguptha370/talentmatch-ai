# TalentMatch AI

**AI-Powered Resume Analyzer and Intelligent Job Matching Platform**

TalentMatch AI is a production-quality full-stack SaaS platform built with **React + TypeScript + Tailwind CSS**, **FastAPI**, and **SQLite** (SQLAlchemy 2.0 ORM + Alembic).

> **Important Estimate Disclaimer**: Resume and ATS compatibility scores are heuristic NLP estimates derived from structure, skills, action verbs, quantified impact cues, and keyword coverage. They are **not** a guarantee of real-world Applicant Tracking System performance or hiring outcomes.

> **Zero `localStorage` Privacy & Security**: Neither `localStorage` nor `sessionStorage` is used anywhere in the frontend. JWT access tokens remain strictly in memory, refresh tokens are stored as SHA-256 hashes in SQLite and transmitted via `HttpOnly` cookies, passwords use **Argon2id**, and uploaded resumes are stored outside the public web root.

---

## Key Features

- **Authentication & RBAC**: Registration, login/logout, Argon2id hashing, in-memory JWT access tokens, rotating HttpOnly refresh cookies, forgot/reset password flow, profile management, and role-based access control (`candidate`, `recruiter`, `admin`).
- **Resume Upload & Parsing**: Validated PDF/DOCX uploads (extension allowlist, MIME & magic-byte checks, 5 MB limit) parsed with **PyMuPDF** and **python-docx** into structured contact info, skills, experience, education, projects, and certifications.
- **AI Resume Analyzer**: Scores skills, experience, education, keywords, structure, and ATS indicators with interactive Recharts radar/bar/gauge visualizations and formatting feedback.
- **Intelligent Job Matching**: Explainable hybrid scoring combining Weighted Skill Overlap (40%), TF-IDF Cosine Similarity (25%), Semantic Similarity (20%, optional Sentence-Transformers with offline fallback), and Experience Fit (15%). Includes filters for location, salary, experience, and job type.
- **AI Resume Improvement Assistant**: Non-fabricating tailoring checklists, summary templates, keyword suggestions, and optional OpenAI API enhancement when `OPENAI_API_KEY` is provided.
- **Recruiter Hiring Hub**: Full job listing CRUD, structured skill weighting, ranked applicant pipelines, shortlisting/interview/rejection updates, and instant notifications.
- **Administrator Console**: Platform KPIs, role distribution charts, user suspension/reactivation, job moderation, and activity audit logs.
- **In-App Notification Center**: Application updates, resume analysis completion alerts, and recruiter notifications.

---

## Architecture

```mermaid
flowchart LR
    SPA[React + Vite + TS<br/>Tailwind + Recharts] -->|Bearer RAM Token +<br/>HttpOnly Cookie| API[FastAPI REST API]
    API --> SEC[Argon2id / JWT / RBAC / Rate Limiter]
    API --> AI[NLP Engine: PyMuPDF, python-docx,<br/>TF-IDF, Semantic Fallback]
    API --> DB[(SQLite · 15 Normalized Tables<br/>SQLAlchemy 2.0 + Alembic)]
    API --> Priv[(Private Resume Storage)]
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/DATABASE.md](docs/DATABASE.md), [docs/API.md](docs/API.md), and [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

---

## Quick Start (Local Development)

### 1. Environment Variables
```bash
cp .env.example .env
```

### 2. Backend Setup (FastAPI + SQLite)
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```
API docs are available at `http://localhost:8000/docs`. On first startup in development mode, the database is idempotently seeded with 8 realistic job postings, a parsed sample candidate resume, matches, applications, notifications, and 3 demo accounts:

| Role | Email | Password |
|------|-------|----------|
| Candidate | `candidate@talentmatch.ai` | `Candidate@1234` |
| Recruiter | `recruiter@talentmatch.ai` | `Recruiter@1234` |
| Admin | `admin@talentmatch.ai` | `Admin@1234` |

### 3. Frontend Setup (React + Vite)
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.

---

## Testing

### Backend (Pytest)
```bash
cd backend
pytest -v
```

### Frontend (Vitest & Build)
```bash
cd frontend
npm run test
npm run build
```

### End-to-End (Playwright)
```bash
cd frontend
npx playwright install chromium
npm run test:e2e
```

---

## Docker Deployment

```bash
cp .env.example .env
docker compose up -d --build
```
- Frontend: `http://localhost:3000`
- Backend API: `http://localhost:8000/api/health`

---

## Contributing & License

Contributions follow Conventional Commits via feature branches and pull requests — see [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under the [MIT License](LICENSE).
