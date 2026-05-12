from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from typing import Any

from ..database import get_user_id, get_board, save_board

router = APIRouter(prefix="/kanban", tags=["kanban"])


async def get_current_user(request: Request) -> int:
    auth = request.headers.get("Authorization")
    if not auth or not auth.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Unauthorized")
    token = auth.split(" ", 1)[1]
    if token != "dummy-token":
        raise HTTPException(status_code=401, detail="Invalid token")
    user_id = await get_user_id("user")
    if user_id is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user_id


class Board(BaseModel):
    # Flexible schema: columns is a list, cards can be a dict (Record) or list
    columns: list[Any]
    cards: Any = None


@router.get("/board")
async def read_board(user_id: int = Depends(get_current_user)):
    return await get_board(user_id)


@router.put("/board")
async def update_board(updated: Board, user_id: int = Depends(get_current_user)):
    data = updated.model_dump()
    await save_board(user_id, data)
    return data
