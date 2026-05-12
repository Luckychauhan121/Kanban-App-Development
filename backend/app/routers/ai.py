import os
import json
import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Any

from .kanban import get_current_user
from ..database import get_board, save_board

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "openai/gpt-oss-120b:free"

SYSTEM_PROMPT = """You are an AI assistant for a Kanban board app.
You will receive the current board state as JSON and the user's message.

The board has this structure:
- columns: array of {id, title, cardIds[]}
- cards: object mapping card id -> {id, title, details}

Respond with valid JSON matching this exact schema:
{
  "reply": "your message to the user",
  "board": null
}

OR if the user wants to create/move/edit/delete cards or rename columns, include the full updated board:
{
  "reply": "your message to the user",
  "board": { "columns": [...], "cards": {...} }
}

Rules:
- Always preserve all existing columns (never remove columns).
- When creating cards, generate a unique id like "card-<random>".
- When moving cards, update cardIds in both source and destination columns.
- Only include "board" when you actually change something.
- Keep replies concise and friendly.
- Return ONLY the JSON object, no markdown fences."""


def get_api_key() -> str:
    key = os.getenv("OPENROUTER_API_KEY", "")
    if not key:
        raise HTTPException(status_code=503, detail="OPENROUTER_API_KEY not configured")
    return key


router = APIRouter(prefix="/ai", tags=["ai"])


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    history: list[Message] = []


class ChatResponse(BaseModel):
    reply: str
    board: Any = None


@router.post("/chat", response_model=ChatResponse)
async def chat(body: ChatRequest, user_id: int = Depends(get_current_user)):
    api_key = get_api_key()
    board = await get_board(user_id)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        *[{"role": m.role, "content": m.content} for m in body.history],
        {
            "role": "user",
            "content": f"Current board:\n{json.dumps(board)}\n\nUser request: {body.message}",
        },
    ]

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            OPENROUTER_API_URL,
            json={"model": MODEL, "messages": messages},
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
        )

    if resp.status_code != 200:
        raise HTTPException(status_code=502, detail=f"Gemini error: {resp.text}")

    raw = resp.json()["choices"][0]["message"]["content"].strip()

    # Strip markdown fences if model wraps output despite instructions
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[-1].rsplit("```", 1)[0].strip()

    try:
        result = json.loads(raw)
    except json.JSONDecodeError:
        return ChatResponse(reply=raw, board=None)

    updated_board = result.get("board")
    if updated_board:
        await save_board(user_id, updated_board)

    return ChatResponse(reply=result.get("reply", ""), board=updated_board)
