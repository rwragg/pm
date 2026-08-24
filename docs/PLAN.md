# Project plan

Process: enrich and approve this plan (Part 1), then execute Parts 2–10 one at a time. **Get explicit user approval before starting each part.** Open questions are listed under the part that owns them; propose a simple default in that part’s plan update if the user has not decided yet.

Parent requirements: root `AGENTS.md`. Frontend demo: `frontend/AGENTS.md`.

---

## Part 1: Plan

### Goal

Produce an actionable plan and document the existing frontend so implementation can proceed in order.

### Checklist

- [x] Review root `AGENTS.md` and existing `docs/PLAN.md`
- [x] Enrich this document with per-part checklists, tests, and success criteria
- [x] Park open technical questions under the parts that own them
- [x] Create `frontend/AGENTS.md` describing the current demo
- [x] User reviews and approves Part 1 (this document + `frontend/AGENTS.md`)

### Status

Approved.

---

## Part 2: Scaffolding

### Goal

Docker + FastAPI backend that serves a hello-world static page and a simple API, with start/stop scripts for Mac, Windows, and Linux.

### Decisions

- Single Docker container only (`pm-app`); FastAPI serves static + API
- Host port **8000**
- Tests: pytest for `/api/hello`, `/api/health`, and `/`; curl smoke after start; stop removes container

### Checklist

- [x] Add backend FastAPI app under `backend/` (uv-managed deps)
- [x] Dockerfile builds image with uv; runs the API server
- [x] Serve a minimal static HTML hello page from FastAPI at `/`
- [x] Add a trivial JSON API route (`GET /api/hello`, `GET /api/health`)
- [x] Load `.env` for future use (`OPENROUTER_API_KEY`; unused in Part 2)
- [x] `scripts/` start + stop for Mac, Windows, Linux
- [x] Update `backend/AGENTS.md` and `scripts/AGENTS.md`
- [x] User approval before Part 3

### Tests

- [x] Backend pytest: hello/health/index
- [x] Start script + curl + stop script

### Status

Approved.
---

## Part 3: Add in Frontend

### Goal

Statically build the existing Next.js Kanban demo and serve it from FastAPI at `/` inside Docker.

### Decisions

- Treat current `frontend/` as UI source of truth (**yes**)
- Add minimal card edit in this part (**yes**)
- Next `output: "export"`; Docker multi-stage builds frontend into `/app/frontend_out`; FastAPI serves it at `/`

### Checklist

- [x] Configure Next for static export
- [x] Docker build frontend; FastAPI serves at `/`
- [x] Keep unit + Playwright green
- [x] Resolve card-edit gap
- [x] User approval before Part 4

### Tests

- [x] `npm run test:unit` passes
- [x] Playwright passes (including edit)
- [x] Docker start: `/` shows Kanban Studio
- [x] Backend pytest still passes

### Success criteria

- Kanban demo at `/` in the container

### Status

Approved.

---

## Part 4: Fake user sign-in

### Goal

Gate Kanban behind `user` / `password` login with logout.

### Decisions

- Auth: HTTP-only signed cookie session (`SessionMiddleware`, cookie `pm_session`)
- Logout: clear server session
- MVP credentials: `user` / `password`

### Checklist

- [x] Login UI at unauthenticated `/`
- [x] Accept only `user` / `password`
- [x] After login, show Kanban; logout returns to login
- [x] Backend `/api/login`, `/api/logout`, `/api/me` (+ `get_current_username` for later board APIs)
- [ ] User approval before Part 5

### Tests

- [x] Backend auth success/failure/logout
- [x] Frontend AuthGate unit tests
- [x] Playwright: gate, bad password, login, logout, board actions
- [x] Docker smoke: login -> board -> logout

### Status

Implemented. Awaiting user approval before Part 5.

---

## Part 5: Database modeling

### Goal

Propose SQLite schema; document in `docs/`; user sign-off before Part 6.

### Open questions

- Five fixed columns matching demo (default)
- Board as JSON blob on `boards` row (default)

---

## Part 6: Backend board API

### Goal

Auth-required read/update board API; create DB if missing; backend tests.

---

## Part 7: Frontend + Backend persistence

### Goal

Frontend uses board API; persists across refresh.

---

## Part 8: AI connectivity

### Goal

OpenRouter + `openai/gpt-oss-120b`; prove with `2+2` test.

---

## Part 9: AI + Kanban structured outputs

### Goal

Chat with board JSON + history; structured reply + optional board update.

### Open questions

- Optional full board replacement (default)
- Persist chat in SQLite; last N messages (default 20)

---

## Part 10: AI chat sidebar UI

### Goal

Sidebar chat; refresh board when AI returns an update.

---

## Cross-cutting standards

- Simplicity first; minimal README; no emojis
- Approval gate before each next part
