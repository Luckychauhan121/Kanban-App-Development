# pyrefly: ignore [missing-import]
import aiosqlite
import json
import os
from typing import Any, Dict, Optional

DB_PATH = os.getenv("DATABASE_URL", "./pm.db")

async def init_db() -> None:
    """Initialize the SQLite database with required tables.
    Creates a simple users table with a single hard‑coded user (username: 'user', password: 'password')
    and a kanban table storing a JSON board per user.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL
            );
            """
        )
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS kanban (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                board_json TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            );
            """
        )
        # Insert default user if not present
        await db.execute(
            "INSERT OR IGNORE INTO users (username, password) VALUES (?, ?)",
            ("user", "password"),
        )
        await db.commit()

async def get_user_id(username: str) -> Optional[int]:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT id FROM users WHERE username = ?", (username,)) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else None

async def verify_user(username: str, password: str) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT password FROM users WHERE username = ?", (username,)
        ) as cursor:
            row = await cursor.fetchone()
            return row is not None and row[0] == password

async def get_board(user_id: int) -> Dict[str, Any]:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT board_json FROM kanban WHERE user_id = ?", (user_id,)
        ) as cursor:
            row = await cursor.fetchone()
            if row:
                return json.loads(row[0])
    # Return default empty board if none exists
    default_board = {
        "columns": [
            {"id": "col-1", "name": "To Do"},
            {"id": "col-2", "name": "In Progress"},
            {"id": "col-3", "name": "Done"},
        ],
        "cards": [],
    }
    await save_board(user_id, default_board)
    return default_board

async def save_board(user_id: int, board: Dict[str, Any]) -> None:
    board_json = json.dumps(board)
    async with aiosqlite.connect(DB_PATH) as db:
        # Delete existing board for user then insert new one
        await db.execute("DELETE FROM kanban WHERE user_id = ?", (user_id,))
        await db.execute(
            "INSERT INTO kanban (user_id, board_json) VALUES (?, ?)",
            (user_id, board_json),
        )
        await db.commit()
