from copy import deepcopy

from fastapi.testclient import TestClient

from pm_backend.db import INITIAL_BOARD
from pm_backend.main import app


def _login(client: TestClient) -> None:
    response = client.post(
        "/api/login", json={"username": "user", "password": "password"}
    )
    assert response.status_code == 200


def test_board_requires_auth() -> None:
    client = TestClient(app)
    assert client.get("/api/board").status_code == 401
    assert client.put("/api/board", json=INITIAL_BOARD).status_code == 401


def test_get_board_seeds_initial_data() -> None:
    client = TestClient(app)
    _login(client)

    response = client.get("/api/board")
    assert response.status_code == 200
    assert response.json() == INITIAL_BOARD


def test_put_board_persists() -> None:
    client = TestClient(app)
    _login(client)

    board = deepcopy(INITIAL_BOARD)
    board["cards"]["card-1"]["title"] = "Updated theme"
    board["columns"][0]["title"] = "Ideas"

    put = client.put("/api/board", json=board)
    assert put.status_code == 200
    assert put.json()["cards"]["card-1"]["title"] == "Updated theme"
    assert put.json()["columns"][0]["title"] == "Ideas"

    get = client.get("/api/board")
    assert get.status_code == 200
    assert get.json() == board


def test_put_board_rejects_wrong_columns() -> None:
    client = TestClient(app)
    _login(client)

    bad = deepcopy(INITIAL_BOARD)
    bad["columns"] = bad["columns"][:4]

    response = client.put("/api/board", json=bad)
    assert response.status_code == 422
