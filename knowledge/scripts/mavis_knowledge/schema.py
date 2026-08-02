"""SQLite schema and migrations.

Defines the tables that back the index:
  - files:     one row per indexed file (path, sha, mtime, indexed_at)
  - chunks:    one row per text chunk (with start/end line, lang)
  - chunks_vec: sqlite-vec virtual table, embeddings
  - chunks_fts: FTS5 virtual table, BM25 keyword search
  - symbols:   function/class/type definitions (extracted from AST)
  - imports:   parsed import statements
  - chunks_meta: per-chunk metadata used by RRF (e.g. file path for display)

The schema is created on first connect. Migrations are appended as ALTERs
or table additions; a `user_version` PRAGMA tracks the current version.
"""

from __future__ import annotations

import sqlite3

# Schema version. Bump when adding tables or columns.
CURRENT_VERSION = 1


def _has_column(conn: sqlite3.Connection, table: str, column: str) -> bool:
    rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
    return any(r[1] == column for r in rows)


def apply(conn: sqlite3.Connection) -> None:
    """Create all tables if missing. Idempotent. Bumps user_version."""
    # Core tables
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS files (
            id         INTEGER PRIMARY KEY,
            path       TEXT NOT NULL UNIQUE,
            sha        TEXT NOT NULL,
            mtime      REAL NOT NULL,
            size       INTEGER NOT NULL,
            indexed_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS chunks (
            id         INTEGER PRIMARY KEY,
            file_id    INTEGER NOT NULL REFERENCES files(id) ON DELETE CASCADE,
            start_line INTEGER NOT NULL,
            end_line   INTEGER NOT NULL,
            text       TEXT NOT NULL,
            lang       TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_chunks_file ON chunks(file_id);

        CREATE TABLE IF NOT EXISTS symbols (
            id      INTEGER PRIMARY KEY,
            file_id INTEGER NOT NULL REFERENCES files(id) ON DELETE CASCADE,
            name    TEXT NOT NULL,
            kind    TEXT NOT NULL,
            line    INTEGER NOT NULL,
            sig     TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_symbols_name ON symbols(name);
        CREATE INDEX IF NOT EXISTS idx_symbols_file ON symbols(file_id);

        CREATE TABLE IF NOT EXISTS imports (
            id      INTEGER PRIMARY KEY,
            file_id INTEGER NOT NULL REFERENCES files(id) ON DELETE CASCADE,
            module  TEXT NOT NULL,
            line    INTEGER NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_imports_file ON imports(file_id);
        CREATE INDEX IF NOT EXISTS idx_imports_module ON imports(module);
        """
    )

    # FTS5 virtual table (created outside executescript because some sqlite
    # builds don't allow it inside a multi-statement script).
    conn.execute(
        """
        CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(
            text,
            content='chunks',
            content_rowid='id'
        )
        """
    )

    # Triggers to keep FTS in sync with chunks
    conn.executescript(
        """
        CREATE TRIGGER IF NOT EXISTS chunks_ai AFTER INSERT ON chunks BEGIN
            INSERT INTO chunks_fts(rowid, text) VALUES (new.id, new.text);
        END;
        CREATE TRIGGER IF NOT EXISTS chunks_ad AFTER DELETE ON chunks BEGIN
            INSERT INTO chunks_fts(chunks_fts, rowid, text) VALUES('delete', old.id, old.text);
        END;
        CREATE TRIGGER IF NOT EXISTS chunks_au AFTER UPDATE ON chunks BEGIN
            INSERT INTO chunks_fts(chunks_fts, rowid, text) VALUES('delete', old.id, old.text);
            INSERT INTO chunks_fts(rowid, text) VALUES (new.id, new.text);
        END;
        """
    )

    conn.execute(f"PRAGMA user_version = {CURRENT_VERSION}")


def create_vec_table(conn: sqlite3.Connection, dim: int) -> None:
    """Create the chunks_vec virtual table. Requires sqlite-vec extension
    to be loaded. Idempotent — does nothing if the table already exists."""
    row = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='chunks_vec'"
    ).fetchone()
    if row is not None:
        return
    conn.execute(
        f"""
        CREATE VIRTUAL TABLE chunks_vec USING vec0(
            chunk_id INTEGER PRIMARY KEY,
            embedding float[{dim}]
        )
        """
    )
