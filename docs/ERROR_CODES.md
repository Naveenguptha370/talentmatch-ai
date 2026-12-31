# API Error Codes Reference

| Status | Meaning | Common Cause |
|---|---|---|
| `400` | Bad Request | Invalid file format/magic bytes, empty upload, expired reset token, missing resume |
| `401` | Unauthorized | Missing, expired, or revoked access/refresh token |
| `403` | Forbidden | Insufficient role permission or cross-account resource access |
| `404` | Not Found | Missing job, resume, notification, or application record |
| `409` | Conflict | Duplicate email registration or duplicate job application |
| `413` | Payload Too Large | Resume exceeds `MAX_UPLOAD_SIZE_MB` |
| `422` | Unprocessable Entity | Pydantic validation failure (weak password, invalid email) |
| `429` | Too Many Requests | Sliding-window rate limit exceeded |
