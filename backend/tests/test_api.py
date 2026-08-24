from pathlib import Path

from fastapi.testclient import TestClient

from pm_backend import main as main_module
from pm_backend.main import FRONTEND_DIR, _PACKAGE_STATIC, app, resolve_frontend_dir

client = TestClient(app)


def test_hello() -> None:
    response = client.get("/api/hello")
    assert response.status_code == 200
    assert response.json() == {"message": "hello world"}


def test_health() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_index_serves_html() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    if FRONTEND_DIR.resolve() == _PACKAGE_STATIC.resolve():
        assert "Hello world" in response.text
    else:
        assert "Kanban Studio" in response.text


def test_resolve_frontend_dir_uses_env(tmp_path: Path, monkeypatch) -> None:
    export_dir = tmp_path / "out"
    export_dir.mkdir()
    (export_dir / "index.html").write_text("<html>Kanban Studio</html>", encoding="utf-8")
    monkeypatch.setenv("FRONTEND_DIR", str(export_dir))
    assert resolve_frontend_dir() == export_dir
    assert main_module.resolve_frontend_dir() == export_dir
