# SQLite schema (Part 5)

Design only. Part 6 creates the DB and board API. Chat tables are reserved for Part 9.

## Decisions

| Question | Choice |
| --- | --- |
| Columns | Five fixed columns matching the demo (`col-backlog`, `col-discovery`, `col-progress`, `col-review`, `col-done`). Titles may be renamed; column count and ids stay fixed. |
| Board storage | One JSON blob per board row, matching frontend `BoardData`. |
| Boards per user | Exactly one (`boards.user_id` unique). |
| Users | Table present for multi-user future. MVP still authenticates hardcoded `user` / `password`; DB row for `user` is created on first board access. |
| DB file | SQLite at `backend/data/pm.db` by default; override with `DATABASE_PATH`. Created (with parent dir) if missing. |
| Chat | Schema reserved below; created/used in Part 9 (last N messages, default 20). |

## Tables

### `users`

| Column | Type | Notes |
| --- | --- | --- |
| `id` | INTEGER PK | Auto-increment |
| `username` | TEXT NOT NULL UNIQUE | Session username (`user` for MVP) |
| `created_at` | TEXT NOT NULL | ISO UTC, default `datetime('now')` |

No password column for MVP (credentials stay hardcoded in auth).

### `boards`

| Column | Type | Notes |
| --- | --- | --- |
| `id` | INTEGER PK | Auto-increment |
| `user_id` | INTEGER NOT NULL UNIQUE | FK -> `users.id`; one board per user |
| `data` | TEXT NOT NULL | JSON `BoardData` |
| `updated_at` | TEXT NOT NULL | ISO UTC, bumped on every write |

### `chat_messages` (Part 9)

| Column | Type | Notes |
| --- | --- | --- |
| `id` | INTEGER PK | Auto-increment |
| `user_id` | INTEGER NOT NULL | FK -> `users.id` |
| `role` | TEXT NOT NULL | `user` or `assistant` |
| `content` | TEXT NOT NULL | Message text |
| `created_at` | TEXT NOT NULL | ISO UTC |

Index on `(user_id, created_at)` for “last N” reads. Part 6 may omit creating this table until Part 9.

## Board JSON (`data`)

Same shape as `frontend/src/lib/kanban.ts`:

```json
{
  "columns": [
    { "id": "col-backlog", "title": "Backlog", "cardIds": ["..."] },
    { "id": "col-discovery", "title": "Discovery", "cardIds": ["..."] },
    { "id": "col-progress", "title": "In Progress", "cardIds": ["..."] },
    { "id": "col-review", "title": "Review", "cardIds": ["..."] },
    { "id": "col-done", "title": "Done", "cardIds": ["..."] }
  ],
  "cards": {
    "card-1": { "id": "card-1", "title": "...", "details": "..." }
  }
}
```

- Card fields: `id`, `title`, `details`
- Column fields: `id`, `title`, `cardIds` (ordered)
- New cards use client-generated ids (`createId`); server stores whatever valid `BoardData` is PUT

## Seed on first access

When an authenticated user has no `users`/`boards` row:

1. Insert `users(username)`
2. Insert `boards(user_id, data)` with the demo `initialData` JSON from `frontend/src/lib/kanban.ts`

## DDL (reference)

```sql
CREATE TABLE users (
  id INTEGER PRIMARY KEY,
  username TEXT NOT NULL UNIQUE,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE boards (
  id INTEGER PRIMARY KEY,
  user_id INTEGER NOT NULL UNIQUE REFERENCES users(id),
  data TEXT NOT NULL,
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Part 9
CREATE TABLE chat_messages (
  id INTEGER PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id),
  role TEXT NOT NULL,
  content TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX idx_chat_messages_user_created
  ON chat_messages (user_id, created_at);
```

## Out of scope for Part 5

- Creating the DB file or migrations (Part 6 — done)
- Board HTTP API (Part 6 — done)
- Frontend wiring (Part 7)
- Chat persistence behavior (Part 9)
