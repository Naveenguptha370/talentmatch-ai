# Environment Variables Reference

| Variable | Default | Purpose |
|---|---|---|
| `SECRET_KEY` | dev placeholder | HMAC secret for signing JWT access tokens (MUST change in prod) |
| `DATABASE_URL` | sqlite path | SQLAlchemy connection URL |
| `CORS_ORIGINS` | localhost origins | Comma-separated allowed frontend origins |
| `COOKIE_SECURE` | `false` | Set `true` behind HTTPS in production |
| `MAX_UPLOAD_SIZE_MB` | `5` | Maximum PDF/DOCX upload size |
| `ENABLE_SENTENCE_TRANSFORMERS` | `false` | Enable optional SBERT semantic encoder |
| `OPENAI_API_KEY` | empty | Optional LLM refinement for improvement assistant |
| `VITE_API_BASE_URL` | `http://localhost:8000/api` | Frontend API base URL |
