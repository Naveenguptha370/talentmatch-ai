# TalentMatch AI

**AI-Powered Resume Analyzer and Intelligent Job Matching Platform**

TalentMatch AI is a full-stack SaaS platform built with **FastAPI**, **React + TypeScript + Tailwind CSS**, and **SQLite** (SQLAlchemy ORM + Alembic). It enables candidates to upload PDF/DOCX resumes securely, receive explainable NLP-powered resume analyses and non-fabricating improvement suggestions, and match against jobs using hybrid TF-IDF/cosine/skill/experience scoring. Recruiters manage job listings and applicants; administrators oversee platform health, users, and moderation.

> **Disclaimer**: Resume and ATS scores are heuristic NLP estimates designed to help improve clarity, structure, and keyword relevance — they are **not** a guarantee of real-world Applicant Tracking System performance or hiring outcomes.

> **Privacy-First Auth**: No browser `localStorage` or `sessionStorage` is used. Access tokens live strictly in memory, while refresh tokens are stored as SHA-256 hashes in SQLite and transmitted via `HttpOnly` cookies. Uploaded resumes are stored outside the public web root and never exposed publicly.

Documentation and setup instructions will be expanded as each module ships.
