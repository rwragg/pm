import os

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel

MVP_USERNAME = "user"
MVP_PASSWORD = "password"

router = APIRouter(prefix="/api")


class LoginRequest(BaseModel):
    username: str
    password: str


def get_current_username(request: Request) -> str:
    username = request.session.get("user")
    if not username:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return username


@router.post("/login")
def login(body: LoginRequest, request: Request) -> dict[str, str]:
    if body.username != MVP_USERNAME or body.password != MVP_PASSWORD:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    request.session.clear()
    request.session["user"] = body.username
    return {"username": body.username}


@router.post("/logout")
def logout(request: Request) -> dict[str, bool]:
    request.session.clear()
    return {"ok": True}


@router.get("/me")
def me(username: str = Depends(get_current_username)) -> dict[str, str]:
    return {"username": username}


def session_secret() -> str:
    return os.getenv("SESSION_SECRET", "pm-dev-session-secret")
