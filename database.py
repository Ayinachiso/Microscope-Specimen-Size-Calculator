"""SQLite helpers for saving and reading microscope calculations."""

from __future__ import annotations

from pathlib import Path
import sqlite3
from typing import Any, Dict, List, Optional

PROJECT_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = PROJECT_DIR / "data.db"


def get_connection(db_path: Path | str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    # Row factory lets me read columns by name, not just by index.
    db_connection = sqlite3.connect(str(db_path))
    db_connection.row_factory = sqlite3.Row
    return db_connection


def init_db(db_path: Path | str = DEFAULT_DB_PATH) -> None:
    # This creates the table once and safely skips if it already exists.
    with get_connection(db_path) as db_connection:
        db_connection.execute(
            """
            CREATE TABLE IF NOT EXISTS records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                measured REAL NOT NULL,
                real REAL NOT NULL,
                microscope TEXT NOT NULL,
                unit TEXT NOT NULL,
                image_path TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        db_connection.commit()


def save_record(
    username: str,
    measured_size_mm: float,
    real_size_mm: float,
    microscope_type: str,
    output_unit: str,
    image_path: Optional[str] = None,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> int:
    clean_name = username.strip()
    if not clean_name:
        raise ValueError("Username is required before saving a record.")

    with get_connection(db_path) as db_connection:
        insert_cursor = db_connection.execute(
            """
            INSERT INTO records (username, measured, real, microscope, unit, image_path)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                clean_name,
                float(measured_size_mm),
                float(real_size_mm),
                microscope_type,
                output_unit,
                image_path,
            ),
        )
        db_connection.commit()
        return int(insert_cursor.lastrowid)


def fetch_records(
    limit: Optional[int] = 100,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> List[Dict[str, Any]]:
    # Newest records first so users see latest work at the top.
    sql_query = """
        SELECT id, username, measured, real, microscope, unit, image_path, created_at
        FROM records
        ORDER BY id DESC
    """

    sql_params: tuple[Any, ...] = ()
    if limit is not None:
        sql_query += " LIMIT ?"
        sql_params = (int(limit),)

    with get_connection(db_path) as db_connection:
        rows = db_connection.execute(sql_query, sql_params).fetchall()

    return [dict(row) for row in rows]


if __name__ == "__main__":
    init_db()
    print(f"Database initialized at: {DEFAULT_DB_PATH}")
