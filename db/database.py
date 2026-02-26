import os
import aiosqlite
from datetime import date, datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "ideas.db")


async def init_db() -> None:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id   INTEGER PRIMARY KEY,
                username  TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS ideas (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id    INTEGER NOT NULL,
                text       TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                date       DATE NOT NULL
            )
        """)
        await db.commit()


async def save_idea(user_id: int, text: str) -> None:
    today = date.today().isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO ideas (user_id, text, date) VALUES (?, ?, ?)",
            (user_id, text, today),
        )
        await db.commit()


async def get_ideas_by_date(user_id: int, target_date: date) -> list[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM ideas WHERE user_id = ? AND date = ? ORDER BY created_at",
            (user_id, target_date.isoformat()),
        ) as cursor:
            rows = await cursor.fetchall()
    return [dict(row) for row in rows]


async def get_ideas_last_days(user_id: int, days: int = 30) -> list[dict]:
    since = (date.today() - timedelta(days=days)).isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM ideas WHERE user_id = ? AND date >= ? ORDER BY date, created_at",
            (user_id, since),
        ) as cursor:
            rows = await cursor.fetchall()
    return [dict(row) for row in rows]


async def get_all_ideas(user_id: int) -> list[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM ideas WHERE user_id = ? ORDER BY date, created_at",
            (user_id,),
        ) as cursor:
            rows = await cursor.fetchall()
    return [dict(row) for row in rows]
