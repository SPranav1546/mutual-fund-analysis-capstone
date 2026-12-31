"""
Bluestock Mutual Fund Analytics V2.0 (B2)
Safe, read-only SQLite database access helpers using pathlib.Path.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "bluestock_mf.db"


def db_exists(db_path: Path = DB_PATH) -> bool:
    """Return True if the SQLite database file exists."""
    return db_path.exists() and db_path.is_file()


@contextmanager
def get_readonly_connection(db_path: Path = DB_PATH) -> Iterator[sqlite3.Connection]:
    """Open SQLite in strict read-only URI mode so the app can never mutate the DB."""
    if not db_exists(db_path):
        raise FileNotFoundError(f"SQLite database not found at {db_path}")
    uri = f"file:{db_path.as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True, check_same_thread=False)
    try:
        yield conn
    finally:
        conn.close()


def query_sql(sql: str, params: tuple | None = None, db_path: Path = DB_PATH) -> pd.DataFrame:
    """Execute a read-only SQL query and return a DataFrame."""
    with get_readonly_connection(db_path) as conn:
        return pd.read_sql_query(sql, conn, params=params)


def get_database_summary(db_path: Path = DB_PATH) -> dict:
    """Return database health status and per-table row counts."""
    if not db_exists(db_path):
        return {"available": False, "path": db_path.name, "size_mb": 0.0, "integrity": "missing", "tables": {}}
    try:
        with get_readonly_connection(db_path) as conn:
            ic = conn.execute("PRAGMA integrity_check").fetchone()
            tables = [
                row[0]
                for row in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
                ).fetchall()
            ]
            counts: dict[str, int] = {}
            for tbl in tables:
                # Table names come strictly from sqlite_master
                counts[tbl] = int(conn.execute(f'SELECT COUNT(*) FROM "{tbl}"').fetchone()[0])
        return {
            "available": True,
            "path": db_path.name,
            "size_mb": round(db_path.stat().st_size / (1024 * 1024), 2),
            "integrity": ic[0] if ic else "unknown",
            "tables": counts,
        }
    except Exception as exc:
        return {
            "available": False,
            "path": db_path.name,
            "size_mb": 0.0,
            "integrity": f"error: {exc}",
            "tables": {},
        }
