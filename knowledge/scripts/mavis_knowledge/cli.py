"""CLI entry point. argparse-based subcommand dispatch.

Subcommands are intentionally thin: they parse their own args, then delegate to
a module under `mavis_knowledge`. This keeps `cli.py` short and each
subcommand testable on its own.
"""

from __future__ import annotations

import argparse
import sys
from typing import Sequence

from rich.console import Console

from mavis_knowledge import __version__

console = Console()


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="mavis-knowledge",
        description="Persistent codebase memory: index, search, retrieve.",
    )
    p.add_argument(
        "--version",
        action="version",
        version=f"mavis-knowledge {__version__}",
    )
    p.add_argument(
        "--workspace",
        type=str,
        default=None,
        help="Path to the repo to operate on (defaults to current dir).",
    )

    sub = p.add_subparsers(dest="cmd", metavar="COMMAND")
    sub.required = True

    # Phase 0
    sub.add_parser("status", help="Show index health: file count, last sync, stale entries.")
    p_ignore = sub.add_parser("ignore", help="Manage ignore patterns.")
    p_ignore.add_argument(
        "action",
        choices=["add", "remove", "list", "reset"],
        help="What to do with the ignore list.",
    )
    p_ignore.add_argument(
        "pattern",
        nargs="?",
        default=None,
        help="Pattern (for add/remove). gitignore-style.",
    )

    # Phase 1
    sub.add_parser("map", help="Generate a 1-page repo map (markdown).")
    sub.add_parser("register", help="Install an auto-load pointer in AGENTS.md or HANDOFF.md.")

    # Phase 2
    sub.add_parser("index", help="Full reindex of the workspace.")
    p_refresh = sub.add_parser("refresh", help="Incremental reindex (delta only).")
    p_refresh.add_argument(
        "--full",
        action="store_true",
        help="Force a full reindex, ignoring the delta check.",
    )
    p_search = sub.add_parser("search", help="Hybrid (semantic + keyword) search.")
    p_search.add_argument("query", help="Search query.")
    p_search.add_argument(
        "--top-k",
        type=int,
        default=10,
        help="Number of results to return (default: 10).",
    )

    # Phase 3
    sub.add_parser("symbol", help="Look up a symbol by name.").add_argument("name")
    sub.add_parser("deps", help="Show imports/importers of a file.").add_argument("path")
    sub.add_parser("impact", help="Show change impact of a file (1-hop by default).").add_argument("path")
    sub.add_parser("pack", help="Build a context pack for a task.").add_argument("task")
    sub.add_parser("read-repo", help="High-level: load repo context for a task.").add_argument("task")

    # Phase 4
    sub.add_parser("eval", help="Run the retrieval eval set.")

    # Bootstrap / doctor
    sub.add_parser("doctor", help="Report dep + symlink status.")
    sub.add_parser("install", help="Install missing deps + create ~/.local/bin symlink.")

    return p


def _dispatch(args: argparse.Namespace) -> int:
    """Route a parsed namespace to its subcommand implementation.

    Subcommand modules will be imported lazily here in later phases. For now
    (Phase 0), only `status` and `ignore` are wired up; the rest print a
    placeholder so the CLI is invokable but honest about what's built.
    """
    if args.cmd == "status":
        from mavis_knowledge.status import run_status

        return run_status(workspace=args.workspace)
    if args.cmd == "ignore":
        from mavis_knowledge.ignore_cmd import run_ignore

        return run_ignore(args.action, args.pattern, workspace=args.workspace)
    if args.cmd == "map":
        from mavis_knowledge.map import run_map

        return run_map(workspace=args.workspace)
    if args.cmd == "register":
        from mavis_knowledge.register import run_register

        return run_register(workspace=args.workspace)
    if args.cmd == "index":
        from mavis_knowledge.indexer import run_index

        from rich.console import Console
        from pathlib import Path

        ws = Path(args.workspace) if args.workspace else Path.cwd()
        ws = ws.resolve()
        console = Console()
        with console.status("[bold green]indexing...[/bold green]") as status:
            def _progress(files, chunks):
                status.update(f"[bold green]indexed {files} files, {chunks} chunks")
            stats = run_index(ws, full=True, progress=_progress)
        console.print(
            f"[green]indexed[/green] {stats['files']} files, "
            f"{stats['chunks']} chunks"
        )
        if stats["errors"]:
            console.print(f"[yellow]{len(stats['errors'])} errors:[/yellow]")
            for e in stats["errors"][:5]:
                console.print(f"  {e}")
        return 0
    if args.cmd == "refresh":
        from mavis_knowledge.indexer import run_index

        from rich.console import Console
        from pathlib import Path

        ws = Path(args.workspace) if args.workspace else Path.cwd()
        ws = ws.resolve()
        console = Console()
        with console.status("[bold green]refreshing...[/bold green]") as status:
            def _progress(files, chunks):
                status.update(f"[bold green]refreshed {files} files, {chunks} new chunks")
            stats = run_index(ws, full=args.full, progress=_progress)
        console.print(
            f"[green]refreshed[/green] {stats['files']} files, "
            f"{stats['chunks']} new chunks"
        )
        return 0
    if args.cmd == "search":
        from mavis_knowledge.search import run_search

        return run_search(args.query, args.top_k, args.workspace)
    if args.cmd == "symbol":
        from mavis_knowledge.symbol_lookup import run_symbol

        return run_symbol(args.name, args.workspace)
    if args.cmd == "deps":
        from mavis_knowledge.graph import run_deps

        return run_deps(args.path, args.workspace)
    if args.cmd == "impact":
        from mavis_knowledge.graph import run_impact

        return run_impact(args.path, args.workspace)
    if args.cmd == "pack":
        from mavis_knowledge.pack import run_pack

        return run_pack(args.task, args.workspace)
    if args.cmd == "read-repo":
        from mavis_knowledge.read_repo import run_read_repo

        return run_read_repo(args.task, args.workspace)
    if args.cmd == "eval":
        from mavis_knowledge.eval import run_eval_cmd

        return run_eval_cmd(args.workspace)
    if args.cmd == "doctor":
        from mavis_knowledge.bootstrap import run_doctor

        return run_doctor()
    if args.cmd == "install":
        from mavis_knowledge.bootstrap import run_install

        return run_install()

    # Placeholders for phases not yet implemented. Honest about the gap rather
    # than silently no-op'ing.
    console.print(
        f"[yellow]'{args.cmd}' is not implemented yet[/yellow] "
        f"(see ~/.mavis/agents/mavis/workspace/plans/knowledge-v3-plan.md)"
    )
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        return _dispatch(args)
    except KeyboardInterrupt:
        console.print("[red]interrupted[/red]")
        return 130


if __name__ == "__main__":
    sys.exit(main())
