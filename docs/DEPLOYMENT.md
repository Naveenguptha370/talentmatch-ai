# Deployment Guide

## Docker Compose (Recommended)

1. Copy `.env.example` to `.env` and set a strong random `SECRET_KEY`:
   ```bash
   cp .env.example .env
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```
2. Set production flags in `.env`:
   - `ENVIRONMENT=production`
   - `DEBUG=false`
   - `COOKIE_SECURE=true` (when served behind HTTPS)
   - `CORS_ORIGINS=https://your-domain.com`
3. Build and launch:
   ```bash
   docker compose up -d --build
   ```
   - Backend API: `http://localhost:8000` (health check: `/api/health`)
   - Frontend SPA (via Nginx reverse proxy): `http://localhost:3000`
4. Persistent volumes:
   - `sqlite_data` mounts `/app/data` (SQLite DB)
   - `resume_uploads` mounts `/app/storage/resumes` (private resume files)

## Health Checks
- `GET /api/health` returns `{"status":"ok","app":"TalentMatch AI","version":"1.0.0","database":"ok"}`.
