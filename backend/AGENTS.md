# Backend

FastAPI service for the Project Management MVP.

## Routes (Part 2+)

- `GET /` - Next static export (Kanban Studio) when `FRONTEND_DIR` / `frontend_out` / `frontend/out` exists; otherwise hello HTML fallback
- `GET /api/hello` - `{"message": "hello world"}`
- `GET /api/health` - `{"status": "ok"}`

## Run

```bash
cd backend
uv sync
uv run uvicorn pm_backend.main:app --reload --host 0.0.0.0 --port 8000
uv run pytest
```

Docker image/container: `pm-app`, port **8000**. Loads project-root `.env` via `--env-file`. Multi-stage build compiles the Next frontend into `/app/frontend_out`.
