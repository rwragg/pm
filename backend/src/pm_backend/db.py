import json
import os
import sqlite3
from pathlib import Path
from typing import Any

FIXED_COLUMN_IDS = [
    "col-backlog",
    "col-discovery",
    "col-progress",
    "col-review",
    "col-done",
]

INITIAL_BOARD: dict[str, Any] = {
    "columns": [
        {"id": "col-backlog", "title": "Backlog", "cardIds": ["card-1", "card-2"]},
        {"id": "col-discovery", "title": "Discovery", "cardIds": ["card-3"]},
        {
            "id": "col-progress",
            "title": "In Progress",
            "cardIds": ["card-4", "card-5"],
        },
        {"id": "col-review", "title": "Review", "cardIds": ["card-6"]},
        {"id": "col-done", "title": "Done", "cardIds": ["card-7", "card-8"]},
    ],
    "cards": {
        "card-1": {
            "id": "card-1",
            "title": "Align roadmap themes",
            "details": "Draft quarterly themes with impact statements and metrics.",
        },
        "card-2": {
            "id": "card-2",
            "title": "Gather customer signals",
            "details": "Review support tags, sales notes, and churn feedback.",
        },
        "card-3": {
            "id": "card-3",
            "title": "Prototype analytics view",
            "details": "Sketch initial dashboard layout and key drill-downs.",
        },
        "card-4": {
            "id": "card-4",
            "title": "Refine status language",
            "details": "Standardize column labels and tone across the board.",
        },
        "card-5": {
            "id": "card-5",
            "title": "Design card layout",
            "details": "Add hierarchy and spacing for scanning dense lists.",
        },
        "card-6": {
            "id": "card-6",
            "title": "QA micro-interactions",
            "details": "Verify hover, focus, and loading states.",
        },
        "card-7": {
            "id": "card-7",
            "title": "Ship marketing page",
            "details": "Final copy approved and asset pack delivered.",
        },
        "card-8": {
            "id": "card-8",
            "title": "Close onboarding sprint",
            "details": "Document release notes and share internally.",
        },
    },
}

CHAT_HISTORY_LIMIT = 20

_DDL = """
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY,
  username TEXT NOT NULL UNIQUE,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS boards (
  id INTEGER PRIMARY KEY,
  user_id INTEGER NOT NULL UNIQUE REFERENCES users(id),
  data TEXT NOT NULL,
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS chat_messages (
  id INTEGER PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id),
  role TEXT NOT NULL,
  content TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_chat_messages_user_created
  ON chat_messages (user_id, created_at);
"""


def get_db_path() -> Path:
    env = os.getenv("DATABASE_PATH")
    if env:
        return Path(env)
    return Path(__file__).resolve().parents[2] / "data" / "pm.db"


def connect() -> sqlite3.Connection:
    path = get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(_DDL)
    return conn


def _get_or_create_user_id(conn: sqlite3.Connection, username: str) -> int:
    row = conn.execute(
        "SELECT id FROM users WHERE username = ?", (username,)
    ).fetchone()
    if row:
        return int(row["id"])
    cur = conn.execute(
        "INSERT INTO users (username) VALUES (?)", (username,)
    )
    return int(cur.lastrowid)


def get_board(username: str) -> dict[str, Any]:
    with connect() as conn:
        user_id = _get_or_create_user_id(conn, username)
        row = conn.execute(
            "SELECT data FROM boards WHERE user_id = ?", (user_id,)
        ).fetchone()
        if row is None:
            data = json.dumps(INITIAL_BOARD)
            conn.execute(
                "INSERT INTO boards (user_id, data) VALUES (?, ?)",
                (user_id, data),
            )
            conn.commit()
            return json.loads(json.dumps(INITIAL_BOARD))
        return json.loads(row["data"])


def put_board(username: str, board: dict[str, Any]) -> dict[str, Any]:
    payload = json.dumps(board)
    with connect() as conn:
        user_id = _get_or_create_user_id(conn, username)
        existing = conn.execute(
            "SELECT id FROM boards WHERE user_id = ?", (user_id,)
        ).fetchone()
        if existing is None:
            conn.execute(
                "INSERT INTO boards (user_id, data) VALUES (?, ?)",
                (user_id, payload),
            )
        else:
            conn.execute(
                """
                UPDATE boards
                SET data = ?, updated_at = datetime('now')
                WHERE user_id = ?
                """,
                (payload, user_id),
            )
        conn.commit()
    return board


def get_chat_messages(username: str, limit: int = CHAT_HISTORY_LIMIT) -> list[dict[str, str]]:
    with connect() as conn:
        user_id = _get_or_create_user_id(conn, username)
        rows = conn.execute(
            """
            SELECT role, content FROM chat_messages
            WHERE user_id = ?
            ORDER BY created_at DESC, id DESC
            LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()
        conn.commit()
        messages = [{"role": row["role"], "content": row["content"]} for row in rows]
        messages.reverse()
        return messages


def append_chat_messages(
    username: str,
    messages: list[tuple[str, str]],
    limit: int = CHAT_HISTORY_LIMIT,
) -> None:
    with connect() as conn:
        user_id = _get_or_create_user_id(conn, username)
        for role, content in messages:
            conn.execute(
                "INSERT INTO chat_messages (user_id, role, content) VALUES (?, ?, ?)",
                (user_id, role, content),
            )
        ids = [
            int(row["id"])
            for row in conn.execute(
                """
                SELECT id FROM chat_messages
                WHERE user_id = ?
                ORDER BY created_at DESC, id DESC
                """,
                (user_id,),
            ).fetchall()
        ]
        if len(ids) > limit:
            for message_id in ids[limit:]:
                conn.execute("DELETE FROM chat_messages WHERE id = ?", (message_id,))
        conn.commit()
