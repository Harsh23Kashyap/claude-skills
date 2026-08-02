"""Graph queries: deps (imports/importers), impact (1-hop change impact)."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path

from mavis_knowledge import storage


@dataclass
class DepEdge:
    file: str
    module: str
    line: int


def deps(workspace: Path, file: str) -> tuple[list[DepEdge], list[DepEdge]]:
    """Return (outgoing, incoming) import edges for a file.

    outgoing: imports this file makes
    incoming: imports of this file (from other files)
    """
    with storage.connection(workspace) as conn:
        out_rows = conn.execute(
            """
            SELECT f.path, i.module, i.line
            FROM imports i JOIN files f ON i.file_id = f.id
            WHERE f.path = ?
            ORDER BY i.line
            """,
            (file,),
        ).fetchall()
        in_rows = conn.execute(
            """
            SELECT f.path, i.module, i.line
            FROM imports i JOIN files f ON i.file_id = f.id
            WHERE i.module = ? OR i.module LIKE ?
            ORDER BY f.path, i.line
            """,
            (file, file.rsplit("/", 1)[-1].rsplit(".", 1)[0]),
        ).fetchall()
    out = [DepEdge(file=r[0], module=r[1], line=r[2]) for r in out_rows]
    inc = [DepEdge(file=r[0], module=r[1], line=r[2]) for r in in_rows]
    return out, inc


def impact(workspace: Path, file: str, depth: int = 1) -> list[str]:
    """Return files transitively affected by changing `file`.

    v1: 1-hop. v2: configurable depth.
    """
    _, incoming = deps(workspace, file)
    affected = {e.file for e in incoming if e.file != file}
    return sorted(affected)


def run_deps(file: str, workspace: str | None) -> int:
    from rich.console import Console
    from rich.table import Table

    ws = Path(workspace) if workspace else Path.cwd()
    ws = ws.resolve()
    out, inc = deps(ws, file)
    if not out and not inc:
        Console().print(f"[yellow]no imports found for[/yellow] {file}")
        return 0
    if out:
        t = Table(title=f"imports FROM {file}", show_header=True, header_style="bold")
        t.add_column("module")
        t.add_column("line", justify="right")
        for e in out:
            t.add_row(e.module, str(e.line))
        Console().print(t)
    if inc:
        Console().print()
        t = Table(title=f"imports OF {file}", show_header=True, header_style="bold")
        t.add_column("file", style="green")
        t.add_column("line", justify="right")
        for e in inc:
            t.add_row(e.file, str(e.line))
        Console().print(t)
    return 0


def run_impact(file: str, workspace: str | None) -> int:
    from rich.console import Console

    ws = Path(workspace) if workspace else Path.cwd()
    ws = ws.resolve()
    affected = impact(ws, file)
    if not affected:
        Console().print(f"[green]no dependents[/green] for {file}")
        return 0
    Console().print(f"[bold]{len(affected)} file(s) affected by changes to {file}:[/bold]")
    for f in affected:
        Console().print(f"  {f}")
    return 0
