"""Context pack: build a bundle of files relevant to a task.

Implementation: search top-K for the task, expand each hit's file by 1 hop
in the import graph (deps), dedupe by file, return an ordered file list.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path

from mavis_knowledge import storage
from mavis_knowledge.graph import deps
from mavis_knowledge.search import search


@dataclass
class PackFile:
    path: str
    relevance: float  # 0..1, how relevant this file is
    reason: str       # "direct" (search hit) | "imports" | "imported_by"


def build(workspace: Path, task: str, top_k: int = 5) -> list[PackFile]:
    """Return a deduped, ordered list of files relevant to `task`."""
    hits = search(workspace, task, top_k=top_k)
    files: dict[str, PackFile] = {}
    for h in hits:
        if h.file in files:
            continue
        files[h.file] = PackFile(path=h.file, relevance=min(1.0, h.score * 10), reason="direct")
    # Expand 1 hop in the import graph
    for path in list(files.keys()):
        out_deps, in_deps = deps(workspace, path)
        for edge in out_deps:
            # Find files that match this module (best-effort: by basename)
            module_basename = edge.module.split(".")[0]
            with storage.connection(workspace) as conn:
                rows = conn.execute(
                    "SELECT path FROM files WHERE path LIKE ? OR path LIKE ? LIMIT 3",
                    (f"%/{module_basename}.py", f"%/{module_basename}/__init__.py"),
                ).fetchall()
            for r in rows:
                p = r[0]
                if p not in files:
                    files[p] = PackFile(path=p, relevance=0.3, reason=f"imports: {edge.module}")
        for edge in in_deps:
            if edge.file in files:
                continue
            files[edge.file] = PackFile(path=edge.file, relevance=0.4, reason=f"imported by: {path}")
    # Sort by relevance desc
    return sorted(files.values(), key=lambda p: -p.relevance)


def run_pack(task: str, workspace: str | None) -> int:
    from rich.console import Console
    from rich.table import Table

    ws = Path(workspace) if workspace else Path.cwd()
    ws = ws.resolve()
    files = build(ws, task)
    if not files:
        Console().print(f"[yellow]no relevant files for[/yellow] {task}")
        return 0
    t = Table(title=f"context pack: {task}", show_header=True, header_style="bold")
    t.add_column("relevance", justify="right", style="cyan")
    t.add_column("file", style="green")
    t.add_column("reason", style="dim")
    for p in files:
        t.add_row(f"{p.relevance:.2f}", p.path, p.reason)
    Console().print(t)
    return 0
