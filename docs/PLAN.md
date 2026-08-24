# Project plan

Process: enrich and approve this plan (Part 1), then execute Parts 2–10 one at a time. **Get explicit user approval before starting each part.** Open questions are listed under the part that owns them; propose a simple default in that part’s plan update if the user has not decided yet.

Parent requirements: root `AGENTS.md`. Frontend: `frontend/AGENTS.md`. Backend: `backend/AGENTS.md`. Schema: `docs/SCHEMA.md`.

**Progress:** Parts 1–8 approved/implemented. Part 9 implemented (awaiting approval).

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
- Python package manager: `uv`; app under `backend/`
- Load project-root `.env` via Docker `--env-file` and `python-dotenv` (`OPENROUTER_API_KEY` reserved for later)
- Start/stop scripts: `scripts/start|stop` for `.sh`, `.ps1`, `.bat`; stop removes container
- Tests: pytest for `/api/hello`, `/api/health`, and `/`; curl smoke after start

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
- Next `output: "export"`; build output `frontend/out`
- Docker multi-stage: Node builds frontend → copy to `/app/frontend_out`; `FRONTEND_DIR` env selects static root
- FastAPI `StaticFiles(html=True)` serves export at `/` (API under `/api/*`)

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

- Auth: Starlette `SessionMiddleware`; HTTP-only cookie `pm_session`
- Cookie: `same_site=lax`, `https_only=False` (local MVP)
- Secret: `SESSION_SECRET` env, dev default `pm-dev-session-secret` if unset
- Logout: clear server session
- MVP credentials: hardcoded `user` / `password` (not stored in DB)
- UI: `AuthGate` → `LoginForm` or `KanbanBoard`; client `fetch` with `credentials: "include"`
- Routes: `POST /api/login`, `POST /api/logout`, `GET /api/me`; helper `get_current_username`
- Playwright: baseURL `http://127.0.0.1:8000`; `scripts/e2e-server.mjs` builds export and runs uvicorn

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
- `users` table for multi-user future; no password column; MVP login stays hardcoded
- Seed `user` + demo board on first board access (implemented in Part 6)
- `chat_messages` reserved for Part 9 (last N = 20); not created until Part 9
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

- SQLite path: `backend/data/pm.db` (override `DATABASE_PATH`); gitignored `backend/data/`
- Schema created on connect via `CREATE TABLE IF NOT EXISTS` (no migration framework)
- stdlib `sqlite3` only; no ORM
- `GET /api/board` + `PUT /api/board`; session auth via `get_current_username`
- Seed demo `INITIAL_BOARD` (same as frontend `initialData`) on first GET for a user
- PUT: full board replace; Pydantic validates fixed column ids in order; card map keys must match `card.id`
- Module layout: `pm_backend/db.py`, `pm_backend/board.py`
- Tests isolate DB with temp `DATABASE_PATH` in `conftest.py`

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

- Client helpers: `frontend/src/lib/board.ts` (`fetchBoard`, `saveBoard`) with `credentials: "include"`
- `KanbanBoard` loads board via `GET /api/board` on mount (shows loading until ready)
- After each mutation (rename, add, edit, delete, move): update local state, then `PUT /api/board` (no debounce; last write wins)
- E2E server sets temp `DATABASE_PATH` for isolation; Playwright waits for successful PUT before reload assertion
- Note: `reuseExistingServer: true` — stop Docker/`pm-app` on :8000 before e2e if an old image is bound there

### Checklist

- [x] Load board from API after login
- [x] Persist rename / add / edit / delete / move
- [x] Unit + Playwright green (including refresh persistence)
- [x] Update `frontend/AGENTS.md` + plan
- [x] User approval before Part 8

### Tests

- [x] `npm run test:unit` passes
- [x] Playwright: board actions + edit survives reload
- [x] Backend pytest still passes

### Success criteria

- Board changes survive page refresh for the signed-in user

### Status

Approved.

---

## Part 8: AI connectivity

### Goal

OpenRouter + `openai/gpt-oss-120b`; prove with a simple `2+2` test.

### Decisions

- Call OpenRouter from the **backend** using `OPENROUTER_API_KEY` from `.env`
- Model: `openai/gpt-oss-120b`
- Official `openai` Python SDK with `base_url=https://openrouter.ai/api/v1`
- Proof: pytest only (no debug route); always calls live OpenRouter (fails if key missing)
- No Kanban / structured board updates yet (that is Part 9)

### Checklist

- [x] Wire OpenRouter client in backend
- [x] Prove connectivity with `2+2` test
- [x] Update `backend/AGENTS.md` + plan
- [x] User approval before Part 9

### Tests

- [x] `tests/test_openrouter.py`: live OpenRouter `2+2` reply contains `4`
- [x] Existing backend pytest suite still passes

### Success criteria

- Backend can call OpenRouter with `openai/gpt-oss-120b`

### Status

Approved.

---

## Part 9: AI + Kanban structured outputs

### Goal

Chat with board JSON + history; structured reply + optional board update.

### Decisions

- Optional full board replacement when the model returns an update (**yes**)
- Persist chat in SQLite `chat_messages`; keep last N messages (**20**)
- Create `chat_messages` table in this part
- Auth-required `GET /api/chat` (history) + `POST /api/chat` (send message)
- Model returns JSON `{reply, board}` via `response_format=json_object`; validate board with existing `BoardData`
- When `board` is present, replace stored board via `put_board`

### Checklist

- [x] Auth-required chat API accepting message + using current board + history
- [x] Structured model response: assistant text + optional full `BoardData`
- [x] Persist/trim chat history
- [x] Backend tests
- [ ] User approval before Part 10

### Tests

- [x] Unauthenticated chat returns 401
- [x] POST stores history; GET returns it
- [x] Model board update persists via `put_board`
- [x] Invalid model board returns 502
- [x] History trimmed to last 20 messages
- [x] Existing backend pytest suite still passes

### Success criteria

- Authenticated client can chat; optional board updates persist; history capped at 20

### Status

Implemented. Awaiting user approval before Part 10.

---

## Part 10: AI chat sidebar UI

### Goal

Sidebar chat; refresh board when AI returns an update.

### Proposed defaults (confirm when starting)

- Chat UI in a sidebar on the Kanban view (authenticated only)
- Send user message to Part 9 API; show assistant reply
- If response includes a board update, replace local board state (and rely on existing persist path / API as designed in Part 9)

### Checklist

- [ ] Sidebar chat UI
- [ ] Wire to chat API
- [ ] Apply board update from AI when present
- [ ] Unit + Playwright coverage for basic chat flow
- [ ] User approval that MVP is complete

### Status

Not started.

---

## Cross-cutting standards

- Simplicity first; minimal README; no emojis
- Approval gate before each next part
- Prefer extending existing UI/API rather than redesigning
- Keep `BoardData` shape stable unless a later part explicitly changes it
