import os
import sqlite3
from collections.abc import Generator
from pathlib import Path


DATABASE_PATH = Path(
    os.getenv(
        "DATABASE_PATH",
        str(Path(__file__).resolve().parents[2] / "database.db"),
    )
)


def get_connection() -> sqlite3.Connection:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database() -> None:
    with get_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS monitors (
                id INTEGER PRIMARY KEY,
                owner_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                origin TEXT NOT NULL CHECK (length(origin) = 3),
                destination TEXT NOT NULL CHECK (length(destination) = 3),
                date_flight TEXT NOT NULL,
                price_target REAL NOT NULL CHECK (price_target > 0),
                currency TEXT NOT NULL DEFAULT 'BRL',
                active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1)),
                create_when TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS price_check (
                id INTEGER PRIMARY KEY,
                monitor_id INTEGER NOT NULL
                    REFERENCES monitors(id) ON DELETE CASCADE,
                date TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                minor_price REAL,
                currency TEXT NOT NULL,
                sales INTEGER NOT NULL DEFAULT 0,
                error TEXT
            );
            """
        )
        monitor_columns = {
            row["name"] for row in connection.execute("PRAGMA table_info(monitors)")
        }
        if "owner_id" not in monitor_columns:
            connection.execute(
                "ALTER TABLE monitors ADD COLUMN owner_id INTEGER REFERENCES users(id) ON DELETE CASCADE"
            )


def get_db() -> Generator[sqlite3.Connection, None, None]:
    connection = get_connection()
    try:
        yield connection
    finally:
        connection.close()
