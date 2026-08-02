"""Storage layout: <workspace>/.claude/knowledge/

Manages the directory and the SQLite database. All other modules depend on
this for paths and connections.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path

KNOWLEDGE_DIR = Path(".claude") / "knowledge"


def knowledge_dir(workspace: Path) -> Path:
    return workspace / KNOWLEDGE_DIR


def graph_md_path(workspace: Path) -> Path:
    """Legacy / human-readable graph (existing v2 format, preserved)."""
    return knowledge_dir(workspace) / "graph.md"


def db_path(workspace: Path) -> Path:
    return knowledge_dir(workspace) / "index.sqlite"


def ignore_path(workspace: Path) -> Path:
    return knowledge_dir(workspace) / "ignore.txt"


def eval_dir(workspace: Path) -> Path:
    return knowledge_dir(workspace) / "eval"


def ensure_layout(workspace: Path) -> Path:
    """Create .claude/knowledge/ if missing. Returns the directory path."""
    d = knowledge_dir(workspace)
    d.mkdir(parents=True, exist_ok=True)
    return d


def connect(workspace: Path) -> sqlite3.Connection:
    """Open a sqlite connection. The DB is created on first connect.

    Enables WAL + foreign keys. Phase 2 will add the chunks/symbols/imports
    schema; for now this is a minimal bootstrap that just creates the file.
    """
    p = db_path(workspace)
    p.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(p))
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def connection(workspace: Path):
    """Context-managed sqlite connection. Auto-commits on success, rolls back
    on exception, always closes."""
    conn = connect(workspace)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
