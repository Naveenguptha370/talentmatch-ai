# Contributing to TalentMatch AI

Thank you for your interest in contributing! Please follow these guidelines to keep the codebase clean, secure, and well-tested.

## Development Workflow

1. Fork or branch from `main` using descriptive branch names:
   - `feature/<scope>` for new features
   - `fix/<scope>` for bug fixes
   - `test/<scope>` for test suites
   - `docs/<scope>` for documentation
   - `refactor/<scope>` for internal improvements
2. Follow **Conventional Commits**:
   - `feat(auth): add refresh token rotation`
   - `fix(upload): reject malformed docx archives`
   - `test(matching): verify skill overlap weights`
   - `docs(api): document dashboard endpoints`
3. Write unit/integration tests for every behavioral change.
4. Ensure CI checks pass locally before opening a PR:
   - Backend: `cd backend && pytest`
   - Frontend: `cd frontend && npm run test && npm run build`
5. Never commit `.env` files, API keys, uploaded resumes, or SQLite database files.

## Pull Request Checklist

- Clear title and description linking the motivation and changes
- Minimal, focused diff addressing one task
- Tests added or updated with verification results noted
- No `localStorage`/`sessionStorage` usage for tokens or sensitive data
- Documentation updated when public APIs or workflows change
