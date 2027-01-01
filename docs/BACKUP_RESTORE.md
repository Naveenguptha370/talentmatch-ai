# SQLite Backup & Restore Runbook

## Hot Online Backup
```bash
sqlite3 backend/data/talentmatch.db ".backup 'backup.db'"
```

## Private Resume Uploads
Archive `backend/storage/resumes/` alongside the database snapshot so `stored_filename` records stay consistent.

## Verification
```bash
sqlite3 backup.db "PRAGMA integrity_check;"
```
