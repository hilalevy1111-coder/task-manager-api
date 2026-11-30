"""
database.py - everything that talks to the database.

This file knows SQL and SQLite.
It does NOT know anything about FastAPI, HTTP or status codes.
"""
import sqlite3

DB_FILE = "team_tasks.db"


def get_db():
    """Open a connection to the database file."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row            # rows behave like dicts: row["name"]
    conn.execute("PRAGMA foreign_keys = ON")  # make SQLite enforce FOREIGN KEY
    return conn


def create_tables():
    """Create the 3 tables (only if they don't exist yet)."""
    conn = get_db()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        name        TEXT NOT NULL,
        email       TEXT NOT NULL UNIQUE,
        created_at  TEXT DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS projects (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        name        TEXT NOT NULL,
        description TEXT,
        created_at  TEXT DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS tasks (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        title       TEXT NOT NULL,
        description TEXT,
        status      TEXT NOT NULL DEFAULT 'todo'
                    CHECK (status IN ('todo', 'in_progress', 'done')),
        priority    TEXT NOT NULL DEFAULT 'medium'
                    CHECK (priority IN ('low', 'medium', 'high')),
        user_id     INTEGER REFERENCES users(id) ON DELETE SET NULL,
        project_id  INTEGER NOT NULL REFERENCES projects(id),
        created_at  TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """)
    conn.commit()
    conn.close()


def fetch_one(table: str, item_id: int):
    """Return one row as a dict, or None if it doesn't exist.

    Note: `table` goes into an f-string, so it must ALWAYS come from our own
    code ("users", "projects", "tasks"), never from the user.
    The id goes through `?`, so it is safe.
    """
    conn = get_db()
    row = conn.execute(f"SELECT * FROM {table} WHERE id = ?", (item_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def fetch_all(table: str):
    """Return all rows of a table as a list of dicts."""
    conn = get_db()
    rows = conn.execute(f"SELECT * FROM {table}").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def execute(sql: str, params=()):
    """Run INSERT / UPDATE / DELETE, save it, and return the new row's id."""
    conn = get_db()
    try:
        cur = conn.execute(sql, params)
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()   # runs even if there was an error