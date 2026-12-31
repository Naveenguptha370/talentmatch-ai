# REST API Documentation

Interactive OpenAPI documentation is automatically served by FastAPI at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

Base prefix: `/api`

## Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register candidate or recruiter, issue access token + HttpOnly refresh cookie |
| POST | `/api/auth/login` | Authenticate credentials and issue token pair |
| POST | `/api/auth/refresh` | Rotate HttpOnly refresh token cookie and return new access token |
| POST | `/api/auth/logout` | Revoke refresh token and clear cookie |
| GET | `/api/auth/me` | Return authenticated user profile |
| POST | `/api/auth/forgot-password` | Generate SHA-256 hashed password reset token |
| POST | `/api/auth/reset-password` | Reset password and revoke active refresh tokens |

## Users & Profiles
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/users/profile` | Retrieve current user profile |
| PUT | `/api/users/profile` | Update profile fields, theme preference, or recruiter company info |

## Resumes
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/resumes/upload` | User | Upload PDF/DOCX (magic-byte + 5 MB validated), parse & auto-analyze |
| GET | `/api/resumes` | User | List user's resumes with summary scores |
| GET | `/api/resumes/{id}` | Owner/Admin | Get parsed details, extracted skills, and analysis |
| POST | `/api/resumes/{id}/primary` | Owner/Admin | Mark resume as primary |
| DELETE | `/api/resumes/{id}` | Owner/Admin | Delete DB record and private disk file |
| POST | `/api/resumes/{id}/analyze` | Owner/Admin | Re-run heuristic analyzer (optionally against a target job) |
| POST | `/api/resumes/{id}/improve` | Owner/Admin | Generate non-fabricating improvement plan |
| GET | `/api/resumes/{id}/download` | Owner/Admin | Download private resume file |

## Jobs
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/jobs` | Public/Optional | Filter by `q`, `location`, `employment_type`, `min_salary`, `max_experience`, `remote_only` |
| GET | `/api/jobs/saved` | User | List saved jobs |
| POST | `/api/jobs` | Recruiter/Admin | Create job listing with structured skills |
| GET | `/api/jobs/{id}` | Public/Optional | Fetch job details |
| PUT | `/api/jobs/{id}` | Owner/Admin | Update job listing |
| DELETE | `/api/jobs/{id}` | Owner/Admin | Delete job listing |
| POST | `/api/jobs/{id}/save` | User | Toggle saved bookmark |

## Intelligent Matching
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/matching/analyze` | User | Compute & persist hybrid match scores |
| GET | `/api/matching/recommendations` | User | Filterable ranked job recommendations |
| GET | `/api/matching/{job_id}` | User | Explainable breakdown for a single job |

## Applications, Dashboards, Notifications, Admin
- `POST /api/applications`, `GET /api/applications`, `PUT /api/applications/{id}/status`
- `GET /api/dashboard/candidate`, `GET /api/dashboard/recruiter`, `GET /api/dashboard/admin`
- `GET /api/notifications`, `PUT /api/notifications/{id}/read`, `PUT /api/notifications/read-all`
- `GET /api/admin/users`, `PUT /api/admin/users/{id}`, `GET /api/admin/jobs`, `PUT /api/admin/jobs/{id}/moderate`, `GET /api/admin/activity-logs`
- `GET /api/health`
