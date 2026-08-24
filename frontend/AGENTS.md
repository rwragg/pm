# Frontend (Kanban Studio demo)

Next.js static UI for the PM MVP. Served by FastAPI after `output: "export"`.

## Stack

- Next.js 16 (App Router), React 19, TypeScript
- Tailwind CSS v4 (`src/app/globals.css`)
- Drag and drop: `@dnd-kit/core` + `@dnd-kit/sortable`
- Unit tests: Vitest + Testing Library
- E2E: Playwright (`tests/kanban.spec.ts`, Chromium, `http://127.0.0.1:8000`)

## Commands

```bash
npm install
npm run dev
npm run test:unit
npm run test:e2e
```

## Data model (`src/lib/kanban.ts`)

```ts
type Card = { id: string; title: string; details: string };
type Column = { id: string; title: string; cardIds: string[] };
type BoardData = { columns: Column[]; cards: Record<string, Card> };
```

Five fixed columns: Backlog, Discovery, In Progress, Review, Done.

## Auth (Part 4)

- Static app loads `AuthGate`: `/api/me` decides login vs board
- Login form posts to `/api/login`; logout posts to `/api/logout`
- Cookie session is HTTP-only (`pm_session`); credentials `user` / `password`

## Board persistence (Part 7)

- `KanbanBoard` loads via `GET /api/board` (`src/lib/board.ts`)
- Mutations (rename, add/edit/delete/move) call `PUT /api/board`
- Playwright e2e server uses a temp `DATABASE_PATH`

## Gaps vs product AGENTS.md (remaining for later parts)

- No AI chat sidebar

## Static export / Docker

- `next.config.ts` sets `output: "export"` (build writes to `frontend/out`)
- Docker multi-stage build runs `npm ci` + `npm run build` and copies `out` to `/app/frontend_out`
- FastAPI serves that directory at `/` (API remains under `/api/*`)

## Agent notes

- Prefer extending this UI rather than redesigning it.
- Keep `BoardData` shape stable.
- Preserve `data-testid` patterns (`column-{id}`, `card-{id}`) used by Playwright.
- Cards support create, edit, delete, and drag-and-drop.
- No emojis. Keep changes simple.
