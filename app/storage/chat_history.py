from __future__ import annotations

import json
import sqlite3
import threading
from contextlib import contextmanager
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterator


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _now() -> str:
    return datetime.now(UTC).isoformat()


class ChatHistoryStore:
    """Store UI-ready text, images, and structured recipe results."""

    def __init__(self, database_path: Path | None = None) -> None:
        self.database_path = database_path or PROJECT_ROOT / "db" / "chat_history.db"
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self.setup()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, timeout=30)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        connection = self._connect()
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def setup(self) -> None:
        with self._lock, self._connection() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS conversations (
                    thread_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    thread_id TEXT NOT NULL,
                    role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
                    content TEXT NOT NULL,
                    image_url TEXT,
                    result_json TEXT,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (thread_id)
                        REFERENCES conversations(thread_id)
                        ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_messages_thread
                ON messages(thread_id, id);
                """
            )

    @staticmethod
    def _title_from_message(content: str, image_url: str | None) -> str:
        compact = " ".join(content.split())
        if compact:
            return compact[:28]
        return "图片食材识别" if image_url else "新会话"

    def append_message(
        self,
        thread_id: str,
        role: str,
        content: str,
        *,
        image_url: str | None = None,
        result: dict[str, Any] | None = None,
    ) -> None:
        timestamp = _now()
        title = self._title_from_message(content, image_url)
        result_json = (
            json.dumps(result, ensure_ascii=False, separators=(",", ":"))
            if result is not None
            else None
        )

        with self._lock, self._connection() as connection:
            connection.execute(
                """
                INSERT INTO conversations(thread_id, title, created_at, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(thread_id) DO UPDATE SET updated_at = excluded.updated_at
                """,
                (thread_id, title, timestamp, timestamp),
            )
            connection.execute(
                """
                INSERT INTO messages(
                    thread_id, role, content, image_url, result_json, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (thread_id, role, content, image_url, result_json, timestamp),
            )

    def get_messages(self, thread_id: str) -> list[dict[str, Any]]:
        with self._lock, self._connection() as connection:
            rows = connection.execute(
                """
                SELECT id, role, content, image_url, result_json, created_at
                FROM messages
                WHERE thread_id = ?
                ORDER BY id ASC
                """,
                (thread_id,),
            ).fetchall()

        return [
            {
                "id": str(row["id"]),
                "role": row["role"],
                "content": row["content"],
                "image_url": row["image_url"],
                "result": json.loads(row["result_json"]) if row["result_json"] else None,
                "created_at": row["created_at"],
            }
            for row in rows
        ]

    def list_threads(self) -> list[dict[str, str]]:
        with self._lock, self._connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    c.thread_id,
                    c.title,
                    c.created_at,
                    c.updated_at,
                    COALESCE(
                        (
                            SELECT m.content
                            FROM messages m
                            WHERE m.thread_id = c.thread_id
                            ORDER BY m.id DESC
                            LIMIT 1
                        ),
                        ''
                    ) AS last_message
                FROM conversations c
                ORDER BY c.updated_at DESC
                """
            ).fetchall()

        return [dict(row) for row in rows]

    def clear_thread(self, thread_id: str) -> None:
        with self._lock, self._connection() as connection:
            connection.execute(
                "DELETE FROM conversations WHERE thread_id = ?",
                (thread_id,),
            )


@lru_cache(maxsize=1)
def get_chat_history_store() -> ChatHistoryStore:
    return ChatHistoryStore()
