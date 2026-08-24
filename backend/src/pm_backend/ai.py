import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
MODEL = "openai/gpt-oss-120b"

_SYSTEM_PROMPT = """You are a Kanban board assistant.
Respond with a single JSON object only:
{"reply": "<message to the user>", "board": <full BoardData or null>}

Rules:
- Always include "reply" (string) and "board" (object or null).
- Set "board" to the full updated BoardData when you create, edit, move, delete cards, or rename columns.
- Set "board" to null when no board change is needed.
- Preserve the five fixed column ids in order: col-backlog, col-discovery, col-progress, col-review, col-done.
- Cards map keys must match each card's id. Card fields: id, title, details.
"""


def _load_env() -> None:
    load_dotenv()
    for parent in Path(__file__).resolve().parents:
        candidate = parent / ".env"
        if candidate.is_file():
            load_dotenv(candidate)
            break


_load_env()


def get_client() -> OpenAI:
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY is not set")
    return OpenAI(base_url=OPENROUTER_BASE_URL, api_key=api_key)


def chat(prompt: str) -> str:
    completion = get_client().chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    return completion.choices[0].message.content or ""


def chat_kanban(
    history: list[dict[str, str]],
    board: dict[str, Any],
    user_message: str,
) -> dict[str, Any]:
    messages: list[dict[str, str]] = [
        {"role": "system", "content": _SYSTEM_PROMPT},
        {
            "role": "system",
            "content": "Current board JSON:\n" + json.dumps(board),
        },
    ]
    messages.extend(history)
    messages.append({"role": "user", "content": user_message})

    completion = get_client().chat.completions.create(
        model=MODEL,
        messages=messages,
        response_format={"type": "json_object"},
    )
    raw = completion.choices[0].message.content or "{}"
    data = json.loads(raw)
    if "reply" not in data:
        raise ValueError("model response missing reply")
    return {
        "reply": str(data["reply"]),
        "board": data.get("board"),
    }
