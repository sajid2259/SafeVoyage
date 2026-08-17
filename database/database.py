from pathlib import Path
import sqlite3
from .schema import SCHEMA, INDEXES, MIGRATIONS

BASE_DIR = Path(__file__).resolve().parent.parent
DB_DIR = BASE_DIR / 'database'
DB_PATH = DB_DIR / 'safevoyage.db'


def get_connection():
    DB_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def initialize_database():
    with get_connection() as conn:
        for sql in SCHEMA:
            conn.execute(sql)
        for sql in MIGRATIONS:
            try:
                conn.execute(sql)
            except sqlite3.OperationalError as exc:
                # Column/table already exists from a previous run - safe to skip.
                if 'duplicate column' not in str(exc).lower():
                    raise
        for sql in INDEXES:
            conn.execute(sql)
        # Backfill bus brand from its operator name for rows created before
        # the `brand` column existed (idempotent - only touches blanks).
        conn.execute(
            """UPDATE buses SET brand = (SELECT name FROM bus_operators o WHERE o.id = buses.operator_id)
               WHERE brand = '' OR brand IS NULL"""
        )
        conn.commit()


def execute_query(sql, params=()):
    with get_connection() as conn:
        cur = conn.execute(sql, params)
        conn.commit()
        return cur.lastrowid


def fetch_one(sql, params=()):
    with get_connection() as conn:
        cur = conn.execute(sql, params)
        row = cur.fetchone()
        return dict(row) if row else None


def fetch_all(sql, params=()):
    with get_connection() as conn:
        cur = conn.execute(sql, params)
        return [dict(row) for row in cur.fetchall()]
