import sqlite3

from fastapi import Request

SCHEMA = """
CREATE TABLE IF NOT EXISTS entries (
    firm_id INTEGER NOT NULL,
    client_ref TEXT NOT NULL,
    external_id TEXT NOT NULL,
    type TEXT NOT NULL,
    amount_cents INTEGER NOT NULL,
    currency TEXT NOT NULL,
    date TEXT NOT NULL,
    UNIQUE (firm_id, external_id)
);
CREATE TRIGGER IF NOT EXISTS entries_no_update BEFORE UPDATE ON entries
BEGIN SELECT RAISE(ABORT, 'entries are append-only'); END;
CREATE TRIGGER IF NOT EXISTS entries_no_delete BEFORE DELETE ON entries
BEGIN SELECT RAISE(ABORT, 'entries are append-only'); END;
"""


def connect(path) -> sqlite3.Connection:
    """Open the SQLite file and create the schema if it is missing."""
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.executescript(SCHEMA)
    return conn


def get_db(request: Request):
    """Yield one connection to this app's database per request."""
    conn = connect(request.app.state.db_path)
    try:
        yield conn
    finally:
        conn.close()
