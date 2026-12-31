# Security Policy

## Supported Versions
| Version | Supported |
|---------|-----------|
| 1.x | Yes |

## Reporting a Vulnerability
Please open a private security advisory on GitHub instead of posting exploit details publicly.

## Security Architecture Highlights
- Argon2id password hashing (`argon2-cffi`)
- In-memory JWT access tokens; zero browser `localStorage` or `sessionStorage`
- SHA-256 hashed refresh and password reset tokens stored in SQLite
- Private disk storage for PDF/DOCX uploads with magic-byte and 5 MB validation
- Parameterized SQLAlchemy ORM queries with SQLite `PRAGMA foreign_keys=ON`
