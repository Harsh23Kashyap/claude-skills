"""First-run bootstrap: install missing deps, create PATH symlink.

Called from `bin/mavis-knowledge` before invoking the CLI. Idempotent:
  - If all required deps are importable, does nothing
  - If some are missing, pip-installs them (with a clear notice)
  - If the symlink in ~/.local/bin is missing, creates it
  - On subsequent runs, both are no-ops

Heavier deps (torch, sentence-transformers) take ~2-5 minutes to install.
We split the install into "core" (rich) and "full" (everything). The user
can opt out of the full install by passing MAVIS_KNOWLEDGE_SKIP_INSTALL=1.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

# Required for any subcommand. Cheap.
# Each entry is (pip_name, import_name). pip_name uses dashes (used by
# `pip install`); import_name uses underscores (used by `import`).

# Required for index/search/symbol/imports/pack/read-repo. Heavy.
# Keep this list small — every dep adds install time.
# Each entry is (pip_name, import_name). pip_name uses dashes (used by
# `pip install`); import_name uses underscores (used by `import`).
FULL_DEPS: tuple[tuple[str, str], ...] = (
    ("rich", "rich"),
    ("tree-sitter", "tree_sitter"),
    ("tree-sitter-python", "tree_sitter_python"),
    ("tree-sitter-rust", "tree_sitter_rust"),
    ("tree-sitter-javascript", "tree_sitter_javascript"),
    ("tree-sitter-typescript", "tree_sitter_typescript"),
    ("tree-sitter-go", "tree_sitter_go"),
    ("sentence-transformers", "sentence_transformers"),
    ("torch", "torch"),
    ("sqlite-vec", "sqlite_vec"),
)

CORE_DEPS: tuple[tuple[str, str], ...] = (("rich", "rich"),)


def _importable(import_name: str) -> bool:
    """True if `import_name` is importable in the current Python."""
    try:
        __import__(import_name)
        return True
    except ImportError:
        return False


def _pip_install(pip_packages: list[str]) -> int:
    """Run `python -m pip install <packages>`. Returns the exit code."""
    cmd = [sys.executable, "-m", "pip", "install", "--quiet", *pip_packages]
    return subprocess.call(cmd)


def _missing(packages: tuple[tuple[str, str], ...]) -> list[tuple[str, str]]:
    return [(pip, imp) for pip, imp in packages if not _importable(imp)]


def ensure_deps(*, full: bool = True, allow_install: bool = True) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """Install missing deps. Returns (core_missing, full_missing) after the call.

    If `allow_install` is False, just reports what's missing without installing.
    """
    core_missing = _missing(CORE_DEPS)
    full_missing = _missing(FULL_DEPS) if full else []
    if not core_missing and not full_missing:
        return [], []
    if not allow_install:
        return core_missing, full_missing
    if os.environ.get("MAVIS_KNOWLEDGE_SKIP_INSTALL") == "1":
        return core_missing, full_missing
    to_install = [pip for pip, _ in (core_missing + full_missing)]
    if not to_install:
        return [], []
    print(f"[mavis-knowledge] installing {len(to_install)} missing dep(s)...", file=sys.stderr)
    print(f"[mavis-knowledge]   (one-time; MAVIS_KNOWLEDGE_SKIP_INSTALL=1 to skip)", file=sys.stderr)
    rc = _pip_install(to_install)
    if rc != 0:
        print(f"[mavis-knowledge] pip install failed with code {rc}", file=sys.stderr)
        return core_missing, full_missing
    return _missing(CORE_DEPS), _missing(FULL_DEPS) if full else []


def ensure_symlink() -> Path | None:
    """Create a symlink at ~/.local/bin/mavis-knowledge pointing to the bin
    script, if ~/.local/bin exists. Returns the symlink path, or None if
    ~/.local/bin is not a directory.
    """
    local_bin = Path.home() / ".local" / "bin"
    if not local_bin.is_dir():
        return None
    # Find our own bin script
    # bootstrap.py is at: ~/.claude/skills/knowledge/scripts/mavis_knowledge/bootstrap.py
    # The bin script is at: ~/.claude/skills/knowledge/bin/mavis-knowledge
    here = Path(__file__).resolve()
    skill_root = here.parents[2]  # scripts/mavis_knowledge/bootstrap.py → 2 levels up
    bin_script = skill_root / "bin" / "mavis-knowledge"
    if not bin_script.exists():
        return None
    target = local_bin / "mavis-knowledge"
    if target.exists() or target.is_symlink():
        # Already there. If it's a different target, leave it alone.
        if target.is_symlink() and target.resolve() == bin_script.resolve():
            return target
        return target  # user has their own thing; don't overwrite
    try:
        target.symlink_to(bin_script)
        return target
    except OSError:
        return None


def doctor() -> dict:
    """Report dep + symlink status. Used by `mavis-knowledge doctor`."""
    return {
        "python": sys.executable,
        "python_version": sys.version.split()[0],
        "core_deps": {pip: _importable(imp) for pip, imp in CORE_DEPS},
        "full_deps": {pip: _importable(imp) for pip, imp in FULL_DEPS},
        "missing_core": [pip for pip, _ in _missing(CORE_DEPS)],
        "missing_full": [pip for pip, _ in _missing(FULL_DEPS)],
        "symlink": str(ensure_symlink() or "(not created)"),
    }


def run_doctor() -> int:
    from rich.console import Console
    from rich.table import Table

    console = Console()
    info = doctor()
    t = Table(title="mavis-knowledge doctor", show_header=True, header_style="bold")
    t.add_column("check")
    t.add_column("status")
    t.add_row("python", f"{info['python']} ({info['python_version']})")
    for name, ok in info["core_deps"].items():
        t.add_row(f"core: {name}", "✓" if ok else "[red]missing[/red]")
    for name, ok in info["full_deps"].items():
        if name in info["core_deps"]:
            continue
        t.add_row(f"full: {name}", "✓" if ok else "[yellow]missing[/yellow]")
    t.add_row("~/.local/bin symlink", info["symlink"])
    console.print(t)
    if info["missing_full"]:
        console.print(
            "\n[dim]run [bold]mavis-knowledge install[/bold] to install missing deps.[/dim]"
        )
    return 0


def run_install() -> int:
    from rich.console import Console

    console = Console()
    console.print("[bold]installing missing deps...[/bold]")
    core_missing, full_missing = ensure_deps(full=True, allow_install=True)
    if not core_missing and not full_missing:
        console.print("[green]all deps already installed[/green]")
    else:
        if core_missing or full_missing:
            console.print(
                f"[red]failed to install:[/red] core={core_missing} full={full_missing}"
            )
            return 1
        console.print("[green]all deps installed[/green]")
    sym = ensure_symlink()
    if sym:
        console.print(f"[green]symlink:[/green] {sym}")
    return 0



