from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ValidationError

from pm_backend.ai import chat_kanban
from pm_backend.auth import get_current_username
from pm_backend.board import BoardData
from pm_backend.db import (
    append_chat_messages,
    get_board,
    get_chat_messages,
    put_board,
)

router = APIRouter(prefix="/api")


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatHistoryResponse(BaseModel):
    messages: list[ChatMessage]


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str
    board: BoardData | None = None


@router.get("/chat")
def read_chat(
    username: Annotated[str, Depends(get_current_username)],
) -> ChatHistoryResponse:
    messages = get_chat_messages(username)
    return ChatHistoryResponse(
        messages=[ChatMessage(role=m["role"], content=m["content"]) for m in messages]
    )


@router.post("/chat")
def post_chat(
    body: ChatRequest,
    username: Annotated[str, Depends(get_current_username)],
) -> ChatResponse:
    message = body.message.strip()
    if not message:
        raise HTTPException(status_code=422, detail="message is required")

    board = get_board(username)
    history = get_chat_messages(username)

    try:
        result = chat_kanban(history, board, message)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"AI request failed: {exc}") from exc

    updated_board: dict[str, Any] | None = None
    if result["board"] is not None:
        try:
            validated = BoardData.model_validate(result["board"])
        except ValidationError as exc:
            raise HTTPException(
                status_code=502, detail=f"AI returned invalid board: {exc}"
            ) from exc
        updated_board = put_board(username, validated.model_dump())

    append_chat_messages(
        username,
        [("user", message), ("assistant", result["reply"])],
    )

    return ChatResponse(
        reply=result["reply"],
        board=BoardData.model_validate(updated_board) if updated_board else None,
    )
