"""Status command: report index health (file count, last sync, schema state).

Replaces the Phase 0 stub. Talks to the real storage layout.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

from rich.console import Console
from rich.table import Table

from mavis_knowledge import storage
from mavis_knowledge.ignore import list_patterns
from mavis_knowledge.scanner import count as scan_count

console = Console()


def _table_exists(conn: sqlite3.Connection, name: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (name,)
    ).fetchone()
    return row is not None


def run_status(workspace: str | None) -> int:
    ws = Path(workspace) if workspace else Path.cwd()
    ws = ws.resolve()

    kdir = storage.knowledge_dir(ws)
    exists = kdir.exists()
    db = storage.db_path(ws)
    graph = storage.graph_md_path(ws)

    file_count = scan_count(ws)

    indexed_files = 0
    chunks = 0
    last_indexed = None
    db_ready = db.exists()
    if db_ready:
        try:
            with storage.connection(ws) as conn:
                if _table_exists(conn, "files"):
                    indexed_files = conn.execute("SELECT COUNT(*) FROM files").fetchone()[0]
                if _table_exists(conn, "chunks"):
                    chunks = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
                if _table_exists(conn, "files") and _table_exists(conn, "files"):
                    row = conn.execute(
                        "SELECT MAX(indexed_at) FROM files"
                    ).fetchone()
                    last_indexed = row[0] if row and row[0] else None
        except sqlite3.DatabaseError as e:
            console.print(f"[yellow]warning:[/yellow] could not read db: {e}")

    sources = list_patterns(ws)

    t = Table(title=f"knowledge status — {ws}", show_header=True, header_style="bold")
    t.add_column("field", style="cyan")
    t.add_column("value")

    t.add_row("knowledge dir", f"{kdir} {'(exists)' if exists else '(missing)'}")
    t.add_row("graph.md", f"{graph} {'✓' if graph.exists() else '—'}")
    t.add_row("index.sqlite", f"{db} {'✓' if db_ready else '—'}")
    t.add_row("files in workspace", str(file_count))
    t.add_row("files indexed", str(indexed_files))
    t.add_row("chunks", str(chunks))
    t.add_row("last indexed", str(last_indexed) if last_indexed else "—")
    t.add_row(
        "ignore patterns",
        f"builtin={len(sources['builtin'])} "
        f"gitignore={len(sources['gitignore'])} "
        f"ignore.txt={len(sources['ignore_txt'])}",
    )
    console.print(t)

    if not exists:
        console.print(
            "\n[dim]tip: run [bold]mavis-knowledge register[/bold] to "
            "initialize the .claude/knowledge/ directory and install the "
            "auto-load pointer.[/dim]"
        )
    elif file_count > 0 and indexed_files == 0:
        console.print(
            "\n[dim]tip: run [bold]mavis-knowledge index[/bold] to build "
            "the index. (Phase 2 — not yet implemented in this build.)[/dim]"
        )
    return 0



