import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from pm_backend.auth import router as auth_router
from pm_backend.auth import session_secret
from pm_backend.board import router as board_router
from pm_backend.chat import router as chat_router


def _load_env() -> None:
    load_dotenv()
    for parent in Path(__file__).resolve().parents:
        candidate = parent / ".env"
        if candidate.is_file():
            load_dotenv(candidate)
            break


_load_env()

_PACKAGE_STATIC = Path(__file__).resolve().parent / "static"


def resolve_frontend_dir() -> Path:
    env_dir = os.getenv("FRONTEND_DIR")
    if env_dir:
        return Path(env_dir)

    docker_dir = Path(__file__).resolve().parents[2] / "frontend_out"
    if docker_dir.is_dir():
        return docker_dir

    local_out = Path(__file__).resolve().parents[3] / "frontend" / "out"
    if local_out.is_dir():
        return local_out

    return _PACKAGE_STATIC


FRONTEND_DIR = resolve_frontend_dir()

app = FastAPI(title="PM Backend")
app.add_middleware(
    SessionMiddleware,
    secret_key=session_secret(),
    session_cookie="pm_session",
    same_site="lax",
    https_only=False,
)
app.include_router(auth_router)
app.include_router(board_router)
app.include_router(chat_router)


@app.get("/api/hello")
def hello() -> dict[str, str]:
    return {"message": "hello world"}


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


# API routes above; static frontend (Next export or hello fallback) at /
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")


def run() -> None:
    import uvicorn

    uvicorn.run("pm_backend.main:app", host="0.0.0.0", port=8000, reload=False)
