import aiosqlite
from datetime import datetime
from config import DB_PATH


async def init():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                description TEXT,
                created_at TEXT NOT NULL
            )
        """)
        await db.commit()


async def add_expense(user_id: int, amount: float, category: str, description: str) -> int:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "INSERT INTO expenses (user_id, amount, category, description, created_at) VALUES (?, ?, ?, ?, ?)",
            (user_id, amount, category, description, ts)
        )
        await db.commit()
        return cursor.lastrowid


async def get_history(user_id: int, limit: int = 10):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM expenses WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
            (user_id, limit)
        )
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]


async def get_monthly_stats(user_id: int, year: int, month: int):
    # returns per-category totals for a given month
    month_str = "{}-{:02d}".format(year, month)
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            """SELECT category, SUM(amount) as total, COUNT(*) as count
               FROM expenses
               WHERE user_id = ? AND created_at LIKE ?
               GROUP BY category
               ORDER BY total DESC""",
            (user_id, month_str + "%")
        )
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]


async def get_monthly_total(user_id: int, year: int, month: int) -> float:
    month_str = "{}-{:02d}".format(year, month)
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE user_id = ? AND created_at LIKE ?",
            (user_id, month_str + "%")
        )
        row = await cursor.fetchone()
        return row[0] if row else 0.0


async def delete_expense(expense_id: int, user_id: int) -> bool:
    """Delete an expense - making sure it belongs to the user doing the deleting."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "DELETE FROM expenses WHERE id = ? AND user_id = ?",
            (expense_id, user_id)
        )
        await db.commit()
        return cursor.rowcount > 0


async def get_expense_by_id(expense_id: int, user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM expenses WHERE id = ? AND user_id = ?",
            (expense_id, user_id)
        )
        row = await cursor.fetchone()
        return dict(row) if row else None
