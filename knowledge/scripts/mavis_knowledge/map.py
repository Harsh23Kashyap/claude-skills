"""Repo map: a 1-2 page markdown summary of the workspace.

This is what the assistant reads on session start instead of rereading the
whole repo. Cheap to generate (no parsing, no embeddings). Phase 2's index
adds the deep stuff on top of this.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from mavis_knowledge.scanner import FileInfo, scan

# Map file extension → language label for the summary
_LANG_BY_EXT: dict[str, str] = {
    ".py": "python",
    ".rs": "rust",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".js": "javascript",
    ".jsx": "javascript",
    ".go": "go",
    ".java": "java",
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".hpp": "cpp",
    ".cs": "csharp",
    ".rb": "ruby",
    ".php": "php",
    ".swift": "swift",
    ".kt": "kotlin",
    ".scala": "scala",
    ".md": "markdown",
    ".mdx": "markdown",
    ".sql": "sql",
    ".sh": "shell",
    ".toml": "config",
    ".yaml": "config",
    ".yml": "config",
    ".json": "config",
    ".xml": "config",
    ".html": "markup",
    ".css": "markup",
    ".scss": "markup",
}


def _language(path: Path) -> str:
    return _LANG_BY_EXT.get(path.suffix.lower(), "other")


def _top_dirs(files: list[FileInfo], n: int = 8) -> list[tuple[str, int, int]]:
    """Top-level directories by file count. Returns [(name, file_count, total_size), ...]."""
    by_dir: dict[str, list[FileInfo]] = {}
    for f in files:
        rel = f.rel_path
        parts = rel.split("/")
        if len(parts) == 1:
            top = "(root)"
        else:
            top = parts[0]
        by_dir.setdefault(top, []).append(f)
    out: list[tuple[str, int, int]] = []
    for name, group in by_dir.items():
        out.append((name, len(group), sum(g.size for g in group)))
    out.sort(key=lambda x: (-x[1], x[0]))
    return out[:n]


def _largest(files: list[FileInfo], n: int = 8) -> list[FileInfo]:
    return sorted(files, key=lambda f: -f.size)[:n]


def _total_loc(files: list[FileInfo]) -> int:
    """Sum of line counts. Cheap — only reads small files. Skips > max_size_kb
    files (same threshold as scanner) to avoid huge reads."""
    total = 0
    for f in files:
        try:
            with f.path.open("rb") as fh:
                total += sum(1 for _ in fh)
        except (OSError, UnicodeDecodeError):
            continue
    return total


def generate(workspace: Path) -> str:
    """Return a markdown repo map. Cheap: scan + read, no parsing."""
    files = scan(workspace)
    if not files:
        return f"# Repo map: {workspace.name}\n\n(empty workspace)\n"

    # language histogram
    langs: Counter[str] = Counter()
    for f in files:
        langs[_language(f.path)] += 1

    # top dirs
    dirs = _top_dirs(files)

    # largest files
    big = _largest(files)

    total_size = sum(f.size for f in files)
    total_loc = _total_loc(files)

    out: list[str] = []
    out.append(f"# Repo map: {workspace.name}")
    out.append("")
    out.append(f"- **Files:** {len(files)}")
    out.append(f"- **Total size:** {total_size / 1024:.1f} KB")
    out.append(f"- **Total lines:** {total_loc:,}")
    out.append("")

    out.append("## Languages")
    out.append("")
    out.append("| language | files |")
    out.append("|----------|------:|")
    for lang, count in langs.most_common():
        out.append(f"| {lang} | {count} |")
    out.append("")

    out.append("## Top-level directories")
    out.append("")
    out.append("| directory | files | size (KB) |")
    out.append("|-----------|------:|----------:|")
    for name, count, size in dirs:
        out.append(f"| {name}/ | {count} | {size / 1024:.1f} |")
    out.append("")

    out.append("## Largest files")
    out.append("")
    out.append("| path | size (KB) |")
    out.append("|------|----------:|")
    for f in big:
        out.append(f"| {f.rel_path} | {f.size / 1024:.1f} |")
    out.append("")

    return "\n".join(out)


def run_map(workspace: str | None) -> int:
    from rich.console import Console

    ws = Path(workspace) if workspace else Path.cwd()
    ws = ws.resolve()
    Console().print(generate(ws))
    return 0
