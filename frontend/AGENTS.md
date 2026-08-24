# Frontend (Kanban Studio demo)

Pure Next.js client demo. No backend, auth, or persistence. Board state lives in React `useState` seeded from `initialData`.

## Stack

- Next.js 16 (App Router), React 19, TypeScript
- Tailwind CSS v4 (`src/app/globals.css`)
- Drag and drop: `@dnd-kit/core` + `@dnd-kit/sortable`
- Unit tests: Vitest + Testing Library
- E2E: Playwright (`tests/kanban.spec.ts`, Chromium, `http://127.0.0.1:3000`)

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

## Gaps vs product AGENTS.md (remaining for later parts)

- No API persistence
- No AI chat sidebar

## Auth (Part 4)

- Static app loads `AuthGate`: `/api/me` decides login vs board
- Login form posts to `/api/login`; logout posts to `/api/logout`
- Cookie session is HTTP-only (`pm_session`); credentials `user` / `password`
- Playwright e2e hits FastAPI on `:8000` (builds export, then serves via `scripts/e2e-server.mjs`)

## Static export / Docker

- `next.config.ts` sets `output: "export"` (build writes to `frontend/out`)
- Docker multi-stage build runs `npm ci` + `npm run build` and copies `out` to `/app/frontend_out`
- FastAPI serves that directory at `/` (API remains under `/api/*`)

## Agent notes

- Prefer extending this UI rather than redesigning it.
- Keep `BoardData` shape stable when wiring the backend unless Part 5 schema decisions require a change.
- Preserve `data-testid` patterns (`column-{id}`, `card-{id}`) used by Playwright.
- Cards support create, edit, delete, and drag-and-drop.
- No emojis. Keep changes simple.
