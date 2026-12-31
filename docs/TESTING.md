# Testing Guide

## Backend (Pytest)
```bash
cd backend
pytest -v
```
Covers auth flows, token rotation, RBAC boundaries, 15-table schema integrity, PDF/DOCX parsing & validation, NLP scoring, hybrid matching, jobs, applications, notifications, and admin moderation.

## Frontend (Vitest)
```bash
cd frontend
npm run test
npm run build
```
Covers formatting utilities, hooks, UI primitives, route pages, and TypeScript compilation.

## End-to-End (Playwright)
```bash
cd frontend
npx playwright install chromium
npm run test:e2e
```
