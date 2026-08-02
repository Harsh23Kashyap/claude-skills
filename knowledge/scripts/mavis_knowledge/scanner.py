"""File scanner: walk a workspace, apply ignore rules, return file metadata.

Used by every phase that needs to know which files are in the indexable set.
The scanner is intentionally cheap — no parsing, no reading, just path + size.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from mavis_knowledge.ignore import IgnoreMatcher


@dataclass(frozen=True)
class FileInfo:
    """Lightweight metadata for a single file under the workspace."""

    path: Path          # absolute path
    rel_path: str       # path relative to workspace
    size: int           # bytes
    mtime: float        # last-modified time (seconds since epoch)


def is_indexable(path: Path, max_size_kb: int) -> bool:
    """Quick check: is this file small enough to be worth indexing?

    Phase 0 default is 500 KB. Larger files are skipped (they'd dominate the
    index and aren't usually valuable as a single chunk). Phase 2 may add
    AST-based chunking for large files.
    """
    try:
        if path.is_dir() or not path.is_file():
            return False
    except OSError:
        return False
    return True


def scan(
    workspace: Path,
    *,
    max_size_kb: int = 500,
    extra_ignore: tuple[str, ...] = (),
) -> list[FileInfo]:
    """Walk the workspace, return all non-ignored files under max_size_kb.

    Symlinks are followed by default. Broken symlinks are skipped silently.
    The workspace is resolved to its canonical path (no symlinks) so that
    rel_path is consistent on macOS where /tmp is a symlink to /private/tmp.
    """
    workspace = workspace.resolve()
    matcher = IgnoreMatcher(workspace, extra=extra_ignore)
    max_bytes = max_size_kb * 1024
    out: list[FileInfo] = []
    for p in workspace.rglob("*"):
        try:
            if not p.is_file():
                continue
        except OSError:
            continue
        if matcher.is_ignored(p):
            continue
        try:
            stat = p.stat()
        except OSError:
            continue
        if stat.st_size > max_bytes:
            continue
        out.append(
            FileInfo(
                path=p,
                rel_path=str(p.relative_to(workspace)),
                size=stat.st_size,
                mtime=stat.st_mtime,
            )
        )
    return out


def count(workspace: Path, **kwargs) -> int:
    """Convenience: just the count, no allocation of FileInfo list."""
    return len(scan(workspace, **kwargs))
