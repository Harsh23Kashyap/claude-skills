"""Symbol lookup. `mavis-knowledge symbol <name>` returns all definitions
and the file/line of each. Optional `kind` filter (function/class/type)."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path

from mavis_knowledge import storage


@dataclass
class SymbolHit:
    name: str
    kind: str
    file: str
    line: int
    sig: str


def lookup(workspace: Path, name: str, kind: str | None = None) -> list[SymbolHit]:
    with storage.connection(workspace) as conn:
        if kind:
            rows = conn.execute(
                """
                SELECT s.name, s.kind, f.path, s.line, s.sig
                FROM symbols s JOIN files f ON s.file_id = f.id
                WHERE s.name = ? AND s.kind = ?
                ORDER BY f.path, s.line
                """,
                (name, kind),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT s.name, s.kind, f.path, s.line, s.sig
                FROM symbols s JOIN files f ON s.file_id = f.id
                WHERE s.name = ?
                ORDER BY f.path, s.line
                """,
                (name,),
            ).fetchall()
    return [SymbolHit(name=r[0], kind=r[1], file=r[2], line=r[3], sig=r[4] or "") for r in rows]


def run_symbol(name: str, workspace: str | None) -> int:
    from rich.console import Console
    from rich.table import Table

    ws = Path(workspace) if workspace else Path.cwd()
    ws = ws.resolve()
    hits = lookup(ws, name)
    if not hits:
        Console().print(f"[yellow]no symbol named[/yellow] {name}")
        return 0
    t = Table(show_header=True, header_style="bold")
    t.add_column("kind", style="cyan")
    t.add_column("name")
    t.add_column("file", style="green")
    t.add_column("line", justify="right")
    t.add_column("sig", style="dim")
    for h in hits:
        t.add_row(h.kind, h.name, h.file, str(h.line), h.sig.split("\n")[0][:80])
    Console().print(t)
    return 0
