"""SQLite persistence, kept independent of the HTTP layer."""
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path


class TaskStore:
    def __init__(self, path: str):
        self.path = path
        Path(path).parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def connect(self):
        with closing(sqlite3.connect(self.path, timeout=5)) as conn:
            conn.row_factory = sqlite3.Row
            with conn:
                yield conn

    def initialize(self) -> None:
        with self.connect() as conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    completed INTEGER NOT NULL DEFAULT 0
                )"""
            )

    @staticmethod
    def _task(row: sqlite3.Row) -> dict:
        task_id, title, completed = row
        return {
            "id": task_id,
            "title": title,
            "completed": bool(completed),
        }

    def list(self) -> list[dict]:
        with self.connect() as conn:
            rows = conn.execute("SELECT id, title, completed FROM tasks ORDER BY id").fetchall()
            return [self._task(row) for row in rows]

    def get(self, task_id: int) -> dict | None:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT id, title, completed FROM tasks WHERE id = ?", (task_id,)
            ).fetchone()
            return self._task(row) if row else None

    def create(self, title: str) -> dict:
        with self.connect() as conn:
            cursor = conn.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
            row = conn.execute(
                "SELECT id, title, completed FROM tasks WHERE id = ?", (cursor.lastrowid,)
            ).fetchone()
            return self._task(row)

    def update(self, task_id: int, title: str | None, completed: bool | None) -> dict | None:
        with self.connect() as conn:
            cursor = conn.execute(
                """UPDATE tasks SET title = COALESCE(?, title),
                   completed = COALESCE(?, completed) WHERE id = ?""",
                (title, completed, task_id),
            )
            if cursor.rowcount == 0:
                return None
            row = conn.execute(
                "SELECT id, title, completed FROM tasks WHERE id = ?", (task_id,)
            ).fetchone()
            return self._task(row)

    def delete(self, task_id: int) -> bool:
        with self.connect() as conn:
            cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            return cursor.rowcount == 1
