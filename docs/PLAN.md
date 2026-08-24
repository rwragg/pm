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
- [x] User approval before Part 5

### Tests

- [x] Backend auth success/failure/logout
- [x] Frontend AuthGate unit tests
- [x] Playwright: gate, bad password, login, logout, board actions
- [x] Docker smoke: login -> board -> logout

### Status

Approved.

---

## Part 5: Database modeling

### Goal

Propose SQLite schema; document in `docs/`; user sign-off before Part 6.

### Decisions

- Five fixed columns matching demo (`col-backlog` … `col-done`); titles renamable, ids/count fixed
- Board stored as JSON blob on `boards.data`, shape = frontend `BoardData`
- One board per user (`boards.user_id` UNIQUE)
- `users` table for multi-user future; MVP login stays hardcoded; seed `user` + demo board on first access
- `chat_messages` reserved for Part 9 (last N = 20); Part 6 need not create it yet
- Full schema: `docs/SCHEMA.md`

### Checklist

- [x] Resolve open questions with defaults above
- [x] Document tables, JSON shape, seed, DDL in `docs/SCHEMA.md`
- [x] Update this plan section
- [x] User approval before Part 6

### Tests

- [x] N/A (design doc only; Part 6 owns DB creation tests)

### Success criteria

- `docs/SCHEMA.md` is clear enough to implement Part 6 without further schema debate

### Status

Approved.

---

## Part 6: Backend board API

### Goal

Auth-required read/update board API; create DB if missing; backend tests.

### Decisions

- SQLite path: `backend/data/pm.db` (override `DATABASE_PATH`)
- `GET /api/board` + `PUT /api/board`; session auth via `get_current_username`
- Seed demo `INITIAL_BOARD` on first GET for a user
- PUT validates fixed column ids (Pydantic); full board replace
- stdlib `sqlite3` only; no ORM

### Checklist

- [x] Create DB + `users`/`boards` if missing
- [x] Implement get/put board persistence
- [x] Auth-required board routes
- [x] Backend tests (auth, seed, persist, bad columns)
- [x] Update `backend/AGENTS.md` + plan
- [x] User approval before Part 7

### Tests

- [x] Unauthenticated board requests return 401
- [x] GET seeds and returns initial board
- [x] PUT then GET persists changes
- [x] PUT with wrong columns returns 422
- [x] Existing hello/health/auth tests still pass

### Success criteria

- Authenticated client can read and update the board in SQLite

### Status

Approved.

---

## Part 7: Frontend + Backend persistence

### Goal

Frontend uses board API; persists across refresh.

### Decisions

- `GET /api/board` on board mount; `PUT /api/board` after each mutation
- Client helpers in `src/lib/board.ts`
- E2E server uses temp `DATABASE_PATH` for isolation

### Checklist

- [x] Load board from API after login
- [x] Persist rename / add / edit / delete / move
- [x] Unit + Playwright green (including refresh persistence)
- [x] Update `frontend/AGENTS.md` + plan
- [ ] User approval before Part 8

### Tests

- [x] `npm run test:unit` passes
- [x] Playwright: board actions + edit survives reload
- [x] Backend pytest still passes

### Success criteria

- Board changes survive page refresh for the signed-in user

### Status

Implemented. Awaiting user approval before Part 8.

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
