# PostgreSQL Migration Checklist (Future v2.0)

1. Provision PostgreSQL 16+ instance and set `DATABASE_URL`.
2. Replace SQLite `PRAGMA` event listener with dialect guard.
3. Verify Alembic migration `0001_initial_schema.py` against PostgreSQL.
4. Optional: adopt `pgvector` for persistent Sentence-Transformers embeddings.
5. Run full Pytest suite against PostgreSQL service container in CI.
