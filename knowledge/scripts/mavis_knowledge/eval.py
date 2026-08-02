"""Eval runner.

Runs the eval set against the current index, reports recall@5 and recall@10.
The eval set is a JSONL file with one query per line. Each line has:
  - query: the natural-language query
  - expected: optional list of file paths the user expects to see in top-K

If `expected` is missing, the eval runner just prints top-K results for
manual inspection (no recall computed).
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path

from mavis_knowledge import storage
from mavis_knowledge.search import search


DEFAULT_EVAL_QUERIES: list[dict] = [
    {"query": "main entry point of the application", "expected": []},
    {"query": "user authentication and login", "expected": []},
    {"query": "database connection and queries", "expected": []},
    {"query": "API endpoint definitions and routes", "expected": []},
    {"query": "configuration loading", "expected": []},
    {"query": "error handling and exceptions", "expected": []},
    {"query": "logging setup", "expected": []},
    {"query": "data validation logic", "expected": []},
    {"query": "test fixtures and helpers", "expected": []},
    {"query": "command line interface entry", "expected": []},
]


def default_eval_path(workspace: Path) -> Path:
    return storage.eval_dir(workspace) / "queries.jsonl"


def write_default_eval(workspace: Path) -> Path:
    p = default_eval_path(workspace)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w") as f:
        for q in DEFAULT_EVAL_QUERIES:
            f.write(json.dumps(q) + "\n")
    return p


@dataclass
class EvalResult:
    query: str
    expected: list[str]
    top_files: list[str]
    recall_at_5: float
    recall_at_10: float


def run_eval(workspace: Path, eval_path: Path | None = None, top_k: int = 10) -> list[EvalResult]:
    eval_path = eval_path or default_eval_path(workspace)
    if not eval_path.exists():
        write_default_eval(workspace)

    results: list[EvalResult] = []
    with eval_path.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            data = json.loads(line)
            query = data["query"]
            expected = data.get("expected", [])
            hits = search(workspace, query, top_k=top_k)
            top_files = [h.file for h in hits]
            if expected:
                recall_5 = sum(1 for e in expected if any(e in t for t in top_files[:5])) / len(expected)
                recall_10 = sum(1 for e in expected if any(e in t for t in top_files[:10])) / len(expected)
            else:
                recall_5 = float("nan")
                recall_10 = float("nan")
            results.append(EvalResult(query=query, expected=expected, top_files=top_files,
                                      recall_at_5=recall_5, recall_at_10=recall_10))
    return results


def run_eval_cmd(workspace: str | None) -> int:
    from rich.console import Console
    from rich.table import Table

    ws = Path(workspace) if workspace else Path.cwd()
    ws = ws.resolve()
    console = Console()
    results = run_eval(ws)
    if not results:
        console.print("[yellow]no eval queries found[/yellow]")
        return 0

    t = Table(title=f"eval — {ws}", show_header=True, header_style="bold")
    t.add_column("query", style="cyan")
    t.add_column("top-1", style="green")
    t.add_column("recall@5", justify="right")
    t.add_column("recall@10", justify="right")
    has_expected = False
    for r in results:
        top = r.top_files[0] if r.top_files else "—"
        if r.expected:
            has_expected = True
            t.add_row(r.query[:40], top[:40], f"{r.recall_at_5:.2f}", f"{r.recall_at_10:.2f}")
        else:
            t.add_row(r.query[:40], top[:40], "—", "—")
    console.print(t)
    if not has_expected:
        console.print(
            "\n[dim]tip: add an `expected` field (list of file path substrings) to "
            "queries.jsonl entries to enable recall metrics.[/dim]"
        )
    return 0
