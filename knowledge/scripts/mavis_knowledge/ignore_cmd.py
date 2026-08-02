"""Ignore command: add/remove/list/reset entries in ignore.txt.

Replaces the Phase 0 stub.
"""

from __future__ import annotations

from pathlib import Path

from rich.console import Console

from mavis_knowledge.ignore import list_patterns
from mavis_knowledge.storage import ignore_path

console = Console()


def _read(workspace: Path) -> list[str]:
    p = ignore_path(workspace)
    if not p.exists():
        return []
    text = p.read_text()
    return [line for line in text.splitlines() if line.strip() and not line.startswith("#")]


def _write(workspace: Path, lines: list[str]) -> None:
    p = ignore_path(workspace)
    p.parent.mkdir(parents=True, exist_ok=True)
    body = "\n".join(lines) + ("\n" if lines else "")
    p.write_text(body)


def _cmd_list(workspace: Path) -> int:
    sources = list_patterns(workspace)
    for src, pats in sources.items():
        label = {"builtin": "builtin", "gitignore": ".gitignore", "ignore_txt": "ignore.txt"}[src]
        if not pats:
            console.print(f"[dim]{label}: (empty)[/dim]")
            continue
        console.print(f"[bold]{label}:[/bold] ({len(pats)})")
        for p in pats:
            console.print(f"  {p}")
    return 0


def _cmd_add(workspace: Path, pattern: str) -> int:
    if not pattern:
        console.print("[red]error:[/red] pattern required for `ignore add`")
        return 2
    existing = _read(workspace)
    if pattern in existing:
        console.print(f"[yellow]already in ignore.txt:[/yellow] {pattern}")
        return 0
    existing.append(pattern)
    _write(workspace, existing)
    console.print(f"[green]added:[/green] {pattern}")
    return 0


def _cmd_remove(workspace: Path, pattern: str) -> int:
    if not pattern:
        console.print("[red]error:[/red] pattern required for `ignore remove`")
        return 2
    existing = _read(workspace)
    if pattern not in existing:
        console.print(f"[yellow]not in ignore.txt:[/yellow] {pattern}")
        return 0
    existing.remove(pattern)
    _write(workspace, existing)
    console.print(f"[green]removed:[/green] {pattern}")
    return 0


def _cmd_reset(workspace: Path) -> int:
    p = ignore_path(workspace)
    if p.exists():
        p.unlink()
    console.print(f"[green]reset:[/green] {p}")
    return 0


def run_ignore(action: str, pattern: str | None, workspace: str | None) -> int:
    ws = Path(workspace) if workspace else Path.cwd()
    ws = ws.resolve()
    if action == "list":
        return _cmd_list(ws)
    if action == "add":
        return _cmd_add(ws, pattern or "")
    if action == "remove":
        return _cmd_remove(ws, pattern or "")
    if action == "reset":
        return _cmd_reset(ws)
    console.print(f"[red]error:[/red] unknown action '{action}'")
    return 2
