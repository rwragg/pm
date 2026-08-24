from copy import deepcopy
from unittest.mock import patch

from fastapi.testclient import TestClient

from pm_backend.db import CHAT_HISTORY_LIMIT, INITIAL_BOARD, get_chat_messages
from pm_backend.main import app


def _login(client: TestClient) -> None:
    response = client.post(
        "/api/login", json={"username": "user", "password": "password"}
    )
    assert response.status_code == 200


def test_chat_requires_auth() -> None:
    client = TestClient(app)
    assert client.get("/api/chat").status_code == 401
    assert client.post("/api/chat", json={"message": "hi"}).status_code == 401


def test_chat_reply_without_board_update() -> None:
    client = TestClient(app)
    _login(client)

    with patch(
        "pm_backend.chat.chat_kanban",
        return_value={"reply": "Hello!", "board": None},
    ):
        response = client.post("/api/chat", json={"message": "hi"})

    assert response.status_code == 200
    assert response.json() == {"reply": "Hello!", "board": None}

    history = client.get("/api/chat")
    assert history.status_code == 200
    assert history.json()["messages"] == [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": "Hello!"},
    ]


def test_chat_applies_board_update() -> None:
    client = TestClient(app)
    _login(client)

    updated = deepcopy(INITIAL_BOARD)
    updated["cards"]["card-1"]["title"] = "AI renamed card"

    with patch(
        "pm_backend.chat.chat_kanban",
        return_value={"reply": "Renamed.", "board": updated},
    ):
        response = client.post("/api/chat", json={"message": "rename card-1"})

    assert response.status_code == 200
    body = response.json()
    assert body["reply"] == "Renamed."
    assert body["board"]["cards"]["card-1"]["title"] == "AI renamed card"

    board = client.get("/api/board")
    assert board.status_code == 200
    assert board.json()["cards"]["card-1"]["title"] == "AI renamed card"


def test_chat_rejects_invalid_board_from_model() -> None:
    client = TestClient(app)
    _login(client)

    bad_board = deepcopy(INITIAL_BOARD)
    bad_board["columns"] = bad_board["columns"][:3]

    with patch(
        "pm_backend.chat.chat_kanban",
        return_value={"reply": "oops", "board": bad_board},
    ):
        response = client.post("/api/chat", json={"message": "break it"})

    assert response.status_code == 502


def test_chat_trims_history() -> None:
    client = TestClient(app)
    _login(client)

    with patch(
        "pm_backend.chat.chat_kanban",
        return_value={"reply": "ok", "board": None},
    ):
        for i in range(CHAT_HISTORY_LIMIT // 2 + 2):
            response = client.post("/api/chat", json={"message": f"msg-{i}"})
            assert response.status_code == 200

    messages = get_chat_messages("user")
    assert len(messages) == CHAT_HISTORY_LIMIT
    assert messages[0]["content"] == "msg-2"
    assert messages[-1]["content"] == "ok"
