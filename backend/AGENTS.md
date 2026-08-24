# Backend

FastAPI service for the Project Management MVP.

## Routes

- `GET /` - Next static export (Kanban Studio) when frontend build present; else hello HTML fallback
- `GET /api/hello` - `{"message": "hello world"}`
- `GET /api/health` - `{"status": "ok"}`
- `POST /api/login` - `{username, password}` -> session cookie (`user` / `password` only)
- `POST /api/logout` - clears session
- `GET /api/me` - current user or 401
- `GET /api/board` - auth-required; returns `BoardData` (seeds demo board on first access)
- `PUT /api/board` - auth-required; replaces board JSON (fixed five column ids)
- `GET /api/chat` - auth-required; last 20 chat messages
- `POST /api/chat` - auth-required; `{message}` -> `{reply, board?}`; may replace board

Session: Starlette `SessionMiddleware`, cookie name `pm_session`, secret from `SESSION_SECRET` (dev default if unset). `get_current_username` in `auth.py` for protected routes.

## Database

- SQLite at `backend/data/pm.db` by default; override with `DATABASE_PATH`
- Schema: `users`, `boards`, `chat_messages` (see `docs/SCHEMA.md`); created if missing
- Chat history trimmed to last 20 messages per user
- Tests use a temp DB via `conftest.py`

## AI (OpenRouter)

- Client in `pm_backend/ai.py` using the official `openai` SDK
- `base_url=https://openrouter.ai/api/v1`, key from `OPENROUTER_API_KEY`
- Model: `openai/gpt-oss-120b`
- `chat_kanban` returns JSON `{reply, board}` (`board` null or full `BoardData`)
- Connectivity proven by `tests/test_openrouter.py` (live `2+2` call)
- Chat API tested in `tests/test_chat.py` (mocked model)

## Run

```bash
cd backend
uv sync
uv run uvicorn pm_backend.main:app --reload --host 0.0.0.0 --port 8000
uv run pytest
```

Docker image/container: `pm-app`, port **8000**. Loads project-root `.env` via `--env-file`. Multi-stage build compiles the Next frontend into `/app/frontend_out`.
