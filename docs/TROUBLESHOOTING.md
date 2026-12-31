# Troubleshooting Guide

## CORS errors during local dev
Verify `CORS_ORIGINS` in `.env` includes `http://localhost:5173` and restart uvicorn.

## Session does not persist after refresh
Ensure both frontend and backend share the same hostname (`localhost` vs `127.0.0.1`) so the `HttpOnly` refresh cookie is sent with `withCredentials: true`.

## PDF text extraction returns empty
Scanned image-only PDFs contain no embedded text layer. Export a text-selectable PDF or DOCX.

## Database migrations out of date
Run `cd backend && alembic upgrade head`.
