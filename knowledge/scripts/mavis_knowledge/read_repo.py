"""read-repo: the high-level "load context for X" command.

Returns a single markdown document with:
  - the repo map (architecture snapshot)
  - a context pack for the task
  - top symbol matches
  - relevant chunk snippets

The agent reads this once on session start instead of rereading the repo.
"""

from __future__ import annotations

from pathlib import Path

from mavis_knowledge import map as map_mod
from mavis_knowledge import pack as pack_mod
from mavis_knowledge import symbol_lookup
from mavis_knowledge.search import search


def generate(workspace: Path, task: str, top_k: int = 5) -> str:
    out: list[str] = []
    out.append(f"# Read repo: {task}")
    out.append("")
    out.append("## Architecture snapshot")
    out.append("")
    # Strip the leading "# Repo map: ..." line from the map for compactness
    raw_map = map_mod.generate(workspace)
    out.append(raw_map)
    out.append("")

    out.append("## Context pack")
    out.append("")
    files = pack_mod.build(workspace, task, top_k=top_k)
    if files:
        for p in files:
            out.append(f"- `{p.path}` — {p.reason} (relevance {p.relevance:.2f})")
    else:
        out.append("(no relevant files)")
    out.append("")

    out.append("## Top chunks")
    out.append("")
    hits = search(workspace, task, top_k=top_k)
    if hits:
        for h in hits:
            out.append(f"### {h.file} (L{h.start_line}-{h.end_line})")
            out.append("```")
            out.append(h.text[:600])
            out.append("```")
            out.append("")
    else:
        out.append("(no chunks)")

    out.append("## Symbol matches")
    out.append("")
    # Crude: extract a likely identifier from the task
    words = [w for w in task.split() if w.isidentifier() and len(w) >= 4]
    seen: set[str] = set()
    for w in words:
        for s in symbol_lookup.lookup(workspace, w):
            key = f"{s.name}:{s.file}:{s.line}"
            if key in seen:
                continue
            seen.add(key)
            out.append(f"- `{s.name}` ({s.kind}) in `{s.file}:{s.line}`")
    if not seen:
        out.append("(no symbol matches)")

    return "\n".join(out)


def run_read_repo(task: str, workspace: str | None) -> int:
    from rich.console import Console

    ws = Path(workspace) if workspace else Path.cwd()
    ws = ws.resolve()
    Console().print(generate(ws, task))
    return 0
