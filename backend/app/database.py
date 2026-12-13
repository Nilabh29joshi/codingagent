import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "tasks.db"

def init_db():
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                prompt TEXT NOT NULL,
                status TEXT NOT NULL,
                result TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

def save_task(task_id: str, prompt: str, status: str, result: str = ""):
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""
            INSERT OR REPLACE INTO tasks(id, prompt, status, result)
            VALUES (?, ?, ?, ?)
        """, (task_id, prompt, status, result))

def get_tasks():
    with sqlite3.connect(DB_PATH) as con:
        con.row_factory = sqlite3.Row
        rows = con.execute(
            "SELECT id, prompt, status, result, created_at FROM tasks ORDER BY created_at DESC LIMIT 50"
        ).fetchall()
        return [dict(row) for row in rows]
