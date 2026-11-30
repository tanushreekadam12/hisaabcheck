import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone

DB_FILE = "hisaab.db"
IST = timezone(timedelta(hours=5, minutes=30))


def connect():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with closing(connect()) as conn, conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                entry_type TEXT NOT NULL
                    CHECK (entry_type IN ('cash_sale', 'expense')),
                amount INTEGER NOT NULL CHECK (amount > 0),
                category TEXT,
                payment_mode TEXT NOT NULL
                    CHECK (payment_mode IN ('cash', 'upi')),
                original_text TEXT
            )
            """
        )


def add_entry(entry_type, amount, payment_mode, category=None, original_text=None):
    created_at = datetime.now(IST).isoformat(timespec="seconds")
    with closing(connect()) as conn, conn:
        conn.execute(
            """
            INSERT INTO entries
                (created_at, entry_type, amount, category,
                 payment_mode, original_text)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (created_at, entry_type, amount, category, payment_mode, original_text),
        )


def get_today_entries():
    today = datetime.now(IST).date().isoformat()
    with closing(connect()) as conn:
        rows = conn.execute(
            "SELECT * FROM entries WHERE created_at LIKE ? ORDER BY id",
            (today + "%",),
        ).fetchall()
    return [dict(row) for row in rows]


def init_cash_table():
    with closing(connect()) as conn, conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS daily_cash (
                day TEXT PRIMARY KEY,
                opening_cash INTEGER NOT NULL CHECK (opening_cash >= 0)
            )
            """
        )


def set_opening_cash(amount):
    today = datetime.now(IST).date().isoformat()
    with closing(connect()) as conn, conn:
        conn.execute(
            "INSERT OR REPLACE INTO daily_cash (day, opening_cash) VALUES (?, ?)",
            (today, amount),
        )


def get_opening_cash():
    today = datetime.now(IST).date().isoformat()
    with closing(connect()) as conn:
        row = conn.execute(
            "SELECT opening_cash FROM daily_cash WHERE day = ?", (today,)
        ).fetchone()
    return None if row is None else row["opening_cash"]


def update_entry_payment(entry_id, payment_mode):
    """Change one entry's payment mode. Returns True if an entry was changed."""
    with closing(connect()) as conn, conn:
        cursor = conn.execute(
            "UPDATE entries SET payment_mode = ? WHERE id = ?",
            (payment_mode, entry_id),
        )
    return cursor.rowcount == 1


def delete_entry(entry_id):
    """Delete one entry. Returns True if an entry was deleted."""
    with closing(connect()) as conn, conn:
        cursor = conn.execute("DELETE FROM entries WHERE id = ?", (entry_id,))
    return cursor.rowcount == 1