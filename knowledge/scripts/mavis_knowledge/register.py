"""Register: install an auto-load pointer in AGENTS.md (or HANDOFF.md).

This is the actual fix for "I have to re-explain the repo to every chat":
after `mavis-knowledge register`, the next chat reads AGENTS.md (which the
agent loads automatically) and sees the pointer to the knowledge graph.
"""

from __future__ import annotations

from pathlib import Path

from rich.console import Console

console = Console()


POINTER_MARKER = "<!-- mavis-knowledge: auto-load pointer -->"


def _pointer_block() -> str:
    """The block of markdown to insert. The marker is used to detect a
    pre-existing install so we can update in place instead of duplicating."""
    return (
        f"{POINTER_MARKER}\n"
        "## Knowledge graph (auto)\n\n"
        "This repo is indexed by `mavis-knowledge`. Before answering code questions:\n\n"
        "1. Read `.claude/knowledge/repo_map.md` (1-page summary of the repo).\n"
        "2. For specific questions, run `mavis-knowledge search \"<query>\"` to "
        "pull the most relevant chunks from the index.\n"
        "3. For symbol lookups, run `mavis-knowledge symbol <name>`.\n"
        "4. For \"what breaks if I change X\", run `mavis-knowledge impact <file>`.\n\n"
        "If the index looks stale, run `mavis-knowledge refresh`. To see the "
        "current state, run `mavis-knowledge status`.\n"
    )


def _strip_existing_block(existing: str) -> str:
    """Remove the old pointer block (from marker to end of its content),
    so we can re-insert at the top."""
    if POINTER_MARKER not in existing:
        return existing
    head, _, rest = existing.partition(POINTER_MARKER)
    # The block ends with a blank line followed by the next "##" section.
    # Drop everything until the next "## " (or end of file).
    rest_lines = rest.splitlines(keepends=True)
    keep_from = len(rest_lines)
    for i, line in enumerate(rest_lines):
        if line.startswith("## ") and not line.startswith("## Knowledge"):
            keep_from = i
            break
    rest = "".join(rest_lines[keep_from:])
    # Recombine, preserving any trailing newline structure
    head = head.rstrip("\n")
    rest = rest.lstrip("\n")
    if rest:
        return head + "\n\n" + rest
    return head + "\n"


def _ensure_pointer(target: Path) -> str:
    """Insert (or update) the pointer block in `target`. Returns the action
    taken: 'created', 'updated', or 'unchanged'.

    Placement: the pointer is inserted right after the first H1 (or at the
    top if no H1). The agent typically reads from the top, so the pointer
    needs to be visible early. Existing pointer blocks are stripped and
    re-inserted at the top, so re-running register moves the pointer.
    """
    block = _pointer_block()
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(block)
        return "created"

    existing = target.read_text()
    # Always strip the old block first (if any), so we re-insert at the top.
    existing = _strip_existing_block(existing)
    if POINTER_MARKER in existing:
        # Should not happen after stripping, but be defensive
        existing = existing.replace(POINTER_MARKER, "")

    # Find insertion point: after first H1, or at the top.
    lines = existing.splitlines(keepends=True)
    insert_at = 0
    for i, line in enumerate(lines):
        if line.lstrip().startswith("# "):
            insert_at = i + 1
            # Skip the H1's metadata blockquote / sub-content (lines that
            # start with '>', are blank, or are sub-headings) — stop at the
            # first "## " heading or at the first non-blank, non-blockquote
            # content line.
            while insert_at < len(lines):
                stripped = lines[insert_at].strip()
                if stripped.startswith("## "):
                    break
                if stripped and not stripped.startswith(">"):
                    break
                insert_at += 1
            break

    head = "".join(lines[:insert_at]).rstrip() + "\n\n"
    tail = "".join(lines[insert_at:])
    if tail and not tail.startswith("\n"):
        tail = "\n" + tail
    target.write_text(head + block + tail)
    return "updated"


def run_register(workspace: str | None) -> int:
    ws = Path(workspace) if workspace else Path.cwd()
    ws = ws.resolve()

    # Ensure the knowledge dir exists so the pointer can refer to its files.
    from mavis_knowledge import storage

    storage.ensure_layout(ws)

    # Pick target: AGENTS.md first, then CLAUDE.md, then HANDOFF.md.
    candidates = [ws / "AGENTS.md", ws / "CLAUDE.md", ws / "HANDOFF.md"]
    target: Path | None = None
    for c in candidates:
        if c.exists():
            target = c
            break
    if target is None:
        target = ws / "AGENTS.md"  # default to AGENTS.md (the agents.md spec)

    action = _ensure_pointer(target)
    console.print(f"[green]{action}:[/green] pointer in [bold]{target}[/bold]")

    # Also write the repo map if it doesn't exist yet (so the next chat has
    # something concrete to read).
    from mavis_knowledge.map import generate as gen_map

    map_path = ws / ".claude" / "knowledge" / "repo_map.md"
    if not map_path.exists():
        map_path.write_text(gen_map(ws))
        console.print(f"[green]created:[/green] {map_path}")
    else:
        # Refresh it — cheap operation.
        map_path.write_text(gen_map(ws))
        console.print(f"[green]refreshed:[/green] {map_path}")
    return 0



