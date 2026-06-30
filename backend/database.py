"""SQLite helper functions for saving and loading conversation history."""

import sqlite3
from pathlib import Path
from typing import Dict, List

from backend.config import settings


# Convert the database path string into a Path object.
DB_PATH = Path(settings.DATABASE_PATH)


def get_connection() -> sqlite3.Connection:
    """Create and return a SQLite connection.

    SQLite stores data in a local file, so it is easy for beginners to use.
    """

    # Make sure the data directory exists before connecting.
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db() -> None:
    """Create the conversations table if it does not already exist."""

    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
        conn.commit()


def save_message(session_id: str, role: str, content: str) -> None:
    """Save one chat message to the database.

    Args:
        session_id: ID that groups messages into one conversation.
        role: Either "user" or "assistant".
        content: Message text.
    """

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO conversations (session_id, role, content)
            VALUES (?, ?, ?);
            """,
            (session_id, role, content),
        )
        conn.commit()


def get_history(session_id: str, limit: int = 20) -> List[Dict[str, str]]:
    """Load recent conversation history for a session.

    The LLM receives this history so it can answer with context.
    We limit the number of messages to avoid sending too much text to the API.
    """

    with get_connection() as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT role, content
            FROM conversations
            WHERE session_id = ?
            ORDER BY id DESC
            LIMIT ?;
            """,
            (session_id, limit),
        ).fetchall()

    # The query returns newest first, so reverse it to chronological order.
    return [dict(row) for row in reversed(rows)]


def clear_history(session_id: str) -> None:
    """Delete all messages for one session.

    This is used by the reset button in the frontend.
    """

    with get_connection() as conn:
        conn.execute("DELETE FROM conversations WHERE session_id = ?;", (session_id,))
        conn.commit()
