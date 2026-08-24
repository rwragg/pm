from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field, model_validator

from pm_backend.auth import get_current_username
from pm_backend.db import FIXED_COLUMN_IDS, get_board, put_board

router = APIRouter(prefix="/api")


class Card(BaseModel):
    id: str
    title: str
    details: str


class Column(BaseModel):
    id: str
    title: str
    cardIds: list[str] = Field(default_factory=list)


class BoardData(BaseModel):
    columns: list[Column]
    cards: dict[str, Card]

    @model_validator(mode="after")
    def validate_fixed_columns(self) -> "BoardData":
        ids = [column.id for column in self.columns]
        if ids != FIXED_COLUMN_IDS:
            raise ValueError(
                f"columns must be exactly {FIXED_COLUMN_IDS} in order"
            )
        for card_id, card in self.cards.items():
            if card_id != card.id:
                raise ValueError(f"cards key {card_id!r} must match card.id")
        return self


@router.get("/board")
def read_board(
    username: Annotated[str, Depends(get_current_username)],
) -> BoardData:
    return BoardData.model_validate(get_board(username))


@router.put("/board")
def update_board(
    body: BoardData,
    username: Annotated[str, Depends(get_current_username)],
) -> BoardData:
    saved = put_board(username, body.model_dump())
    return BoardData.model_validate(saved)
