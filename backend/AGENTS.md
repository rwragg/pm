# Backend

FastAPI service for the Project Management MVP.

## Routes

- `GET /` - Next static export (Kanban Studio) when frontend build present; else hello HTML fallback
- `GET /api/hello` - `{"message": "hello world"}`
- `GET /api/health` - `{"status": "ok"}`
- `POST /api/login` - `{username, password}` -> session cookie (`user` / `password` only)
- `POST /api/logout` - clears session
- `GET /api/me` - current user or 401

Session: Starlette `SessionMiddleware`, cookie name `pm_session`, secret from `SESSION_SECRET` (dev default if unset). `get_current_username` in `auth.py` for future protected board routes.

## Run

```bash
cd backend
uv sync
uv run uvicorn pm_backend.main:app --reload --host 0.0.0.0 --port 8000
uv run pytest
```

Docker image/container: `pm-app`, port **8000**. Loads project-root `.env` via `--env-file`. Multi-stage build compiles the Next frontend into `/app/frontend_out`.
