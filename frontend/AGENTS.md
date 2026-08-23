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

## Gaps vs product AGENTS.md

- No sign-in, API, persistence, or AI sidebar
- Cards not editable after create
- Not configured for static export / Docker yet

## Agent notes

- Prefer extending this UI rather than redesigning it.
- Preserve `data-testid` patterns (`column-{id}`, `card-{id}`).
- No emojis. Keep changes simple.
