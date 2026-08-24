from fastapi.testclient import TestClient

from pm_backend.main import app


def test_me_requires_auth() -> None:
    client = TestClient(app)
    response = client.get("/api/me")
    assert response.status_code == 401


def test_login_success_and_me() -> None:
    client = TestClient(app)
    response = client.post(
        "/api/login", json={"username": "user", "password": "password"}
    )
    assert response.status_code == 200
    assert response.json() == {"username": "user"}

    me = client.get("/api/me")
    assert me.status_code == 200
    assert me.json() == {"username": "user"}


def test_login_failure() -> None:
    client = TestClient(app)
    response = client.post(
        "/api/login", json={"username": "user", "password": "wrong"}
    )
    assert response.status_code == 401

    me = client.get("/api/me")
    assert me.status_code == 401


def test_logout_clears_session() -> None:
    client = TestClient(app)
    client.post("/api/login", json={"username": "user", "password": "password"})
    assert client.get("/api/me").status_code == 200

    logout = client.post("/api/logout")
    assert logout.status_code == 200
    assert logout.json() == {"ok": True}
    assert client.get("/api/me").status_code == 401
