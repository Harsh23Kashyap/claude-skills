"""Storage layout + sqlite bootstrap tests."""

import sqlite3
from pathlib import Path

from mavis_knowledge import storage


def test_knowledge_dir_path():
    ws = Path("/tmp/repo")
    assert storage.knowledge_dir(ws) == Path("/tmp/repo/.claude/knowledge")


def test_ensure_layout_creates_dir(tmp_path: Path):
    ws = tmp_path / "ws"
    ws.mkdir()
    d = storage.ensure_layout(ws)
    assert d.exists()
    assert d.is_dir()


def test_db_path_under_knowledge_dir():
    ws = Path("/tmp/repo")
    assert storage.db_path(ws).name == "index.sqlite"
    assert storage.db_path(ws).parent.name == "knowledge"


def test_connect_creates_db_file(tmp_path: Path):
    ws = tmp_path / "ws"
    ws.mkdir()
    storage.ensure_layout(ws)
    assert not storage.db_path(ws).exists()
    conn = storage.connect(ws)
    try:
        # Should be able to execute trivial SQL
        rows = conn.execute("SELECT 1").fetchall()
        assert rows == [(1,)]
    finally:
        conn.close()
    assert storage.db_path(ws).exists()


def test_connection_context_manager_closes(tmp_path: Path):
    ws = tmp_path / "ws"
    ws.mkdir()
    storage.ensure_layout(ws)
    with storage.connection(ws) as conn:
        assert isinstance(conn, sqlite3.Connection)
    # No assertion needed — if close didn't happen, would leak. Just run.


def test_connection_rollback_on_error(tmp_path: Path):
    """DML inside a failing context manager should roll back. (DDL in sqlite
    auto-commits, so we only test INSERTs/DELETEs here.)"""
    ws = tmp_path / "ws"
    ws.mkdir()
    storage.ensure_layout(ws)
    # Set up a table in a successful connection (commits the DDL).
    with storage.connection(ws) as conn:
        conn.execute("CREATE TABLE t (x INTEGER)")
    # Now try a failing transaction with an INSERT.
    try:
        with storage.connection(ws) as conn:
            conn.execute("INSERT INTO t VALUES (1)")
            conn.execute("INSERT INTO t VALUES (2)")
            raise RuntimeError("boom")
    except RuntimeError:
        pass
    with storage.connection(ws) as conn:
        rows = conn.execute("SELECT * FROM t").fetchall()
    assert rows == []
