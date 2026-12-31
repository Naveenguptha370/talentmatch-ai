# Database Schema Documentation

TalentMatch AI uses a normalized **15-table SQLite schema** managed via **SQLAlchemy 2.0 ORM** and **Alembic migrations** (`backend/migrations/versions/0001_initial_schema.py`). Foreign key enforcement (`PRAGMA foreign_keys=ON`) and WAL journaling (`PRAGMA journal_mode=WAL`) are enabled on every SQLite connection.

## Tables

| # | Table | Purpose | Key Constraints / Relationships |
|---|-------|---------|-------------------------------|
| 1 | `users` | Accounts & roles (`candidate`, `recruiter`, `admin`) | Unique `email`, Argon2id `hashed_password` |
| 2 | `user_profiles` | Extended profile, URLs, experience & `theme_preference` | 1:1 `user_id` FK (`CASCADE`) |
| 3 | `recruiters` | Recruiter company metadata & verification status | 1:1 `user_id` FK (`CASCADE`) |
| 4 | `refresh_tokens` | Hashed refresh sessions for rotation/revocation | Unique `token_hash` (SHA-256), `user_id` FK |
| 5 | `password_reset_tokens` | Single-use hashed password reset tokens | Unique `token_hash` (SHA-256), `user_id` FK |
| 6 | `resumes` | Uploaded resume metadata, raw text & parsed JSON | `user_id` FK (`CASCADE`), private `stored_filename` |
| 7 | `resume_analysis` | Multi-dimensional scores, feedback & disclaimer | 1:1 `resume_id` FK (`CASCADE`) |
| 8 | `extracted_skills` | Canonical skills with category, confidence & section | Unique `(resume_id, skill_name)` |
| 9 | `jobs` | Job postings with salary, experience & status | `recruiter_id` FK (`CASCADE`), indexed location/type |
| 10 | `job_skills` | Weighted required/optional skills per job | Unique `(job_id, skill_name)` |
| 11 | `job_matches` | Persisted explainable hybrid match breakdowns | Unique `(resume_id, job_id)`, indexed `overall_score` |
| 12 | `applications` | Candidate applications, cover letters & stages | Unique `(job_id, candidate_id)` |
| 13 | `saved_jobs` | Candidate bookmarked roles | Unique `(user_id, job_id)` |
| 14 | `notifications` | In-app notification center items | `user_id` FK, indexed `(user_id, is_read)` |
| 15 | `activity_logs` | Audit trail for key platform actions | `user_id` FK (`SET NULL`), indexed `action` |

## Migrations

```bash
cd backend
alembic upgrade head
```
