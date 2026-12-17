"""SQLite connection and table setup for PROJECTFINDIT."""

import sqlite3
from pathlib import Path


DATABASE_PATH = Path("data") / "projectfindit.db"


def get_connection():
    """Create a SQLite connection and enable foreign key checks."""
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(str(DATABASE_PATH))
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    """Create the four PROJECTFINDIT tables if they do not exist."""
    connection = get_connection()
    try:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS lost_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_name TEXT NOT NULL,
                category TEXT NOT NULL,
                color TEXT NOT NULL,
                location TEXT NOT NULL,
                description TEXT NOT NULL,
                lost_at TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS found_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_name TEXT NOT NULL,
                category TEXT NOT NULL,
                color TEXT NOT NULL,
                location TEXT NOT NULL,
                description TEXT NOT NULL,
                found_at TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS matches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lost_item_id INTEGER NOT NULL,
                found_item_id INTEGER NOT NULL,
                score REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT NOT NULL,
                FOREIGN KEY (lost_item_id) REFERENCES lost_items(id),
                FOREIGN KEY (found_item_id) REFERENCES found_items(id)
            )
            """
        )

        # Existing databases may not have the status column yet.
        match_columns = connection.execute("PRAGMA table_info(matches)").fetchall()
        if not any(column[1] == "status" for column in match_columns):
            connection.execute(
                "ALTER TABLE matches ADD COLUMN status TEXT NOT NULL DEFAULT 'pending'"
            )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        connection.commit()
    finally:
        connection.close()


def insert_lost_item(item_name, category, color, location, description, lost_at, created_at):
    """Insert one lost report and return its new database ID."""
    connection = get_connection()
    try:
        cursor = connection.execute(
            """
            INSERT INTO lost_items
                (item_name, category, color, location, description, lost_at, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (item_name, category, color, location, description, lost_at, created_at),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def insert_found_item(item_name, category, color, location, description, found_at, created_at):
    """Insert one found report and return its new database ID."""
    connection = get_connection()
    try:
        cursor = connection.execute(
            """
            INSERT INTO found_items
                (item_name, category, color, location, description, found_at, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (item_name, category, color, location, description, found_at, created_at),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def get_lost_items():
    """Return all lost reports as dictionaries."""
    connection = get_connection()
    connection.row_factory = sqlite3.Row
    try:
        rows = connection.execute(
            "SELECT * FROM lost_items ORDER BY id DESC"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


def get_found_items():
    """Return all found reports as dictionaries."""
    connection = get_connection()
    connection.row_factory = sqlite3.Row
    try:
        rows = connection.execute(
            "SELECT * FROM found_items ORDER BY id DESC"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


def save_match_score(lost_item_id, found_item_id, score, created_at):
    """Insert or refresh one persisted lost/found match score."""
    connection = get_connection()
    try:
        row = connection.execute(
            """
            SELECT id FROM matches
            WHERE lost_item_id = ? AND found_item_id = ?
            """,
            (lost_item_id, found_item_id),
        ).fetchone()

        if row:
            match_id = row[0]
            connection.execute(
                "UPDATE matches SET score = ?, created_at = ? WHERE id = ?",
                (score, created_at, match_id),
            )
        else:
            cursor = connection.execute(
                """
                INSERT INTO matches
                    (lost_item_id, found_item_id, score, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (lost_item_id, found_item_id, score, created_at),
            )
            match_id = cursor.lastrowid

        connection.commit()
        return match_id
    finally:
        connection.close()


def insert_chat_message(session_id, role, message, created_at):
    """Insert one user or assistant chat message."""
    connection = get_connection()
    try:
        connection.execute(
            """
            INSERT INTO chat_history (session_id, role, message, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (session_id, role, message, created_at),
        )
        connection.commit()
    finally:
        connection.close()


def get_chat_history(session_id):
    """Return chat messages for one browser session in order."""
    connection = get_connection()
    try:
        rows = connection.execute(
            """
            SELECT role, message
            FROM chat_history
            WHERE session_id = ?
            ORDER BY id ASC
            """,
            (session_id,),
        ).fetchall()
        return [{"role": row[0], "message": row[1]} for row in rows]
    finally:
        connection.close()


def clear_chat_history(session_id):
    """Delete chat messages for one browser session."""
    connection = get_connection()
    try:
        connection.execute(
            "DELETE FROM chat_history WHERE session_id = ?",
            (session_id,),
        )
        connection.commit()
    finally:
        connection.close()


def get_table_names():
    """Return the project table names currently in SQLite."""
    connection = get_connection()
    try:
        rows = connection.execute(
            "SELECT name FROM sqlite_master WHERE type = ? ORDER BY name",
            ("table",),
        ).fetchall()
        return [row[0] for row in rows]
    finally:
        connection.close()


def get_match_status(match_id):
    """Return the persisted review status for a match."""
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT status FROM matches WHERE id = ?",
            (match_id,),
        ).fetchone()
        return row[0] if row else None
    finally:
        connection.close()


def update_match_status(match_id, status):
    """Update a match status and return whether the match existed."""
    connection = get_connection()
    try:
        cursor = connection.execute(
            "UPDATE matches SET status = ? WHERE id = ?",
            (status, match_id),
        )
        connection.commit()
        return cursor.rowcount > 0
    finally:
        connection.close()
