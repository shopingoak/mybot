# database.py
import aiosqlite
from datetime import datetime
from config import DB_PATH


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price INTEGER NOT NULL,
                channel TEXT NOT NULL,
                language TEXT NOT NULL
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER NOT NULL,
                username TEXT,
                full_name TEXT,
                phone TEXT,
                course_id INTEGER,
                course_name TEXT,
                amount INTEGER,
                created_at TEXT,
                FOREIGN KEY(course_id) REFERENCES courses(id)
            )
        """)
        await db.commit()


# ---------- COURSES ----------

async def add_course(name: str, price: int, channel: str, language: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO courses (name, price, channel, language) VALUES (?, ?, ?, ?)",
            (name, price, channel, language),
        )
        await db.commit()


async def get_courses():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM courses ORDER BY id DESC")
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]


async def get_course_by_id(course_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM courses WHERE id = ?", (course_id,))
        row = await cursor.fetchone()
        return dict(row) if row else None


# ---------- USERS / REGISTRATIONS ----------

async def add_user(telegram_id: int, username: str, full_name: str,
                    phone: str, course_id: int, course_name: str, amount: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO users
               (telegram_id, username, full_name, phone, course_id, course_name, amount, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (telegram_id, username, full_name, phone, course_id, course_name,
             amount, datetime.now().strftime("%Y-%m-%d %H:%M")),
        )
        await db.commit()


async def get_all_users():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM users ORDER BY id DESC")
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]
