"""Ignore pattern handling.

Three sources, in priority order (later wins):
  1. Built-in defaults: vendor/, target/, node_modules/, .git/, .venv/, etc.
  2. The repo's own .gitignore (if present)
  3. <workspace>/.claude/knowledge/ignore.txt (user-added per-project)

Returns a callable `is_ignored(path: Path) -> bool` for use by the scanner.
"""

from __future__ import annotations

from fnmatch import fnmatch
from pathlib import Path

BUILTIN_DEFAULTS: tuple[str, ...] = (
    # VCS / metadata
    ".git",
    ".svn",
    ".hg",
    # The knowledge index itself — never index our own database
    ".claude/knowledge",
    # Build / vendored
    "vendor",
    "node_modules",
    "target",
    "dist",
    "build",
    "out",
    ".next",
    ".nuxt",
    ".svelte-kit",
    ".turbo",
    # Python
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".tox",
    ".venv",
    "venv",
    "env",
    ".eggs",
    "*.egg-info",
    # Lock files / large generated
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "Cargo.lock",
    # Binaries / images
    "*.png",
    "*.jpg",
    "*.jpeg",
    "*.gif",
    "*.webp",
    "*.ico",
    "*.pdf",
    "*.zip",
    "*.tar",
    "*.tar.gz",
    "*.tgz",
    "*.whl",
    "*.pyc",
    "*.so",
    "*.dylib",
    "*.dll",
    "*.o",
    "*.obj",
    "*.class",
    # Common heavy data
    "*.parquet",
    "*.arrow",
    "*.feather",
    "*.h5",
    "*.hdf5",
    "*.pkl",
    "*.pickle",
    # Editor / OS
    ".DS_Store",
    ".idea",
    ".vscode",
    "*.swp",
    "*.swo",
)


def _strip_comments_and_blanks(text: str) -> list[str]:
    out: list[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        out.append(line)
    return out


def _load_gitignore(workspace: Path) -> tuple[str, ...]:
    p = workspace / ".gitignore"
    if not p.exists():
        return ()
    try:
        return tuple(_strip_comments_and_blanks(p.read_text()))
    except OSError:
        return ()


def _load_ignore_txt(workspace: Path) -> tuple[str, ...]:
    from mavis_knowledge.storage import ignore_path

    p = ignore_path(workspace)
    if not p.exists():
        return ()
    try:
        return tuple(_strip_comments_and_blanks(p.read_text()))
    except OSError:
        return ()


class IgnoreMatcher:
    """Build an `is_ignored(path)` predicate from the three sources.

    Patterns are matched against each path part AND the full relative path.
    So `target` matches a directory called `target` anywhere, and
    `**/vendor/**` matches a vendor subdir at any depth.
    """

    def __init__(self, workspace: Path, extra: tuple[str, ...] = ()) -> None:
        self.workspace = workspace
        self.hard_patterns: tuple[str, ...] = BUILTIN_DEFAULTS
        self.soft_patterns: tuple[str, ...] = (
            *_load_gitignore(workspace),
            *_load_ignore_txt(workspace),
            *extra,
        )
        self.patterns: tuple[str, ...] = (*self.hard_patterns, *self.soft_patterns)

    @staticmethod
    def _apply_patterns(
        rel_str: str, parts: tuple[str, ...], patterns: tuple[str, ...], *, allow_negation: bool
    ) -> bool | None:
        """Return ignored state after patterns, or None if no rule matched."""
        ignored: bool | None = None
        for raw_pat in patterns:
            negate = allow_negation and raw_pat.startswith("!")
            pat = raw_pat[1:] if negate else raw_pat
            pat = pat.rstrip("/")
            if not pat:
                continue
            if IgnoreMatcher._pattern_matches(rel_str, parts, pat):
                ignored = not negate if negate else True
        return ignored

    @staticmethod
    def _pattern_matches(rel_str: str, parts: tuple[str, ...], pat: str) -> bool:
        """Return True if `pat` matches the relative path."""
        if not pat:
            return False
        for part in parts:
            if fnmatch(part, pat):
                return True
        if fnmatch(rel_str, pat):
            return True
        if pat.startswith("**/") and fnmatch(rel_str, pat[3:]):
            return True
        if "/" in pat and (rel_str == pat or rel_str.startswith(pat + "/")):
            return True
        return False

    def is_ignored(self, path: Path) -> bool:
        """True if the path is ignored after applying patterns in order.

        Supports gitignore negation: a leading ``!`` on a pattern un-ignores
        paths that matched earlier rules. Later rules win, same as git.
        """
        try:
            rel = path.relative_to(self.workspace)
        except ValueError:
            rel = path
        rel_str = str(rel)
        parts = rel.parts
        if self._apply_patterns(rel_str, parts, self.hard_patterns, allow_negation=False):
            return True
        soft = self._apply_patterns(rel_str, parts, self.soft_patterns, allow_negation=True)
        return bool(soft)


def list_patterns(workspace: Path) -> dict[str, tuple[str, ...]]:
    """Return the resolved pattern sources, for inspection (status / ignore list)."""
    return {
        "builtin": BUILTIN_DEFAULTS,
        "gitignore": _load_gitignore(workspace),
        "ignore_txt": _load_ignore_txt(workspace),
    }
