# pm — Project Management MVP

A full-stack Kanban board with an AI assistant that can create, edit, and move cards. Built as a course project to practice AI-assisted (agentic) development end to end.

## Stack

- **Frontend:** Next.js (TypeScript)
- **Backend:** Python FastAPI — serves the built frontend at `/`
- **AI:** OpenRouter chat sidebar (`openai/gpt-oss-120b`)
- **Database:** SQLite (created on first run)
- **Packaging:** Docker

## Features

- Sign in (hardcoded `user` / `password` for the MVP; multi-user schema is in place)
- One Kanban board per user, with renamable columns
- Drag-and-drop, plus create / edit / move cards
- AI chat sidebar that can create, edit, or move one or more cards

## Run

Easiest path: the start/stop scripts in `scripts/` (Linux/macOS: `start.sh`, Windows: `start.bat` / `start.ps1`).

Or with Docker, from the repo root:

```bash
docker build -t pm .
docker run -p 8000:8000 pm
```

Then open http://localhost:8000 and sign in with `user` / `password`.

> The AI chat needs an `OPENROUTER_API_KEY` in a `.env` in the project root.

## Development

Built with an `AGENTS.md`-driven workflow — a spec file per area (root, `backend/`, `frontend/`) that states the requirements and technical decisions, then builds and tests against it. See those files for the full spec.

- Frontend tests: Playwright and Vitest
- Backend tests: `backend/tests/`