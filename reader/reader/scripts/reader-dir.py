#!/usr/bin/env python3
"""reader-dir.py — Recursive directory inventory for /reader <dir> mode.

Walks a directory recursively, groups files by subdirectory, estimates
reading cost, and returns a structured reading plan for Claude to execute.

Usage:
  python3 reader-dir.py inventory <dir> [--max-files N] [--max-size-mb N]
  python3 reader-dir.py tree <dir>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

# Reuse the same skip/passthrough config as reader-convert.py
SKIP_DIRS = {
    ".git", "node_modules", "__pycache__", ".venv", "venv", "env",
    "vendor", "third_party", "external", ".build", "build", "dist",
    "target", ".reader-index", ".DS_Store", ".idea", ".vscode",
    "Pods", "DerivedData", ".gradle", ".maven",
}

SKIP_EXTENSIONS = {
    ".pyc", ".pyo", ".class", ".o", ".so", ".dylib", ".a", ".lib",
    ".exe", ".bin", ".lock", ".db-wal", ".db-shm",
}

# Text-readable extensions (fast to process)
TEXT_EXTS = {
    ".txt", ".md", ".rst", ".org", ".csv", ".json", ".jsonl", ".xml",
    ".yaml", ".yml", ".toml", ".ini", ".cfg", ".env", ".properties",
    ".log", ".sql", ".html", ".htm", ".svg", ".graphql", ".proto",
    ".diff", ".patch", ".puml", ".drawio", ".har",
    ".py", ".js", ".ts", ".jsx", ".tsx", ".swift", ".m", ".mm",
    ".c", ".cpp", ".h", ".hpp", ".java", ".kt", ".go", ".rs",
    ".sh", ".bash", ".zsh", ".rb", ".php", ".r", ".lua", ".pl",
    ".scala", ".ex", ".exs", ".clj", ".hs", ".ml", ".f90",
    ".storyboard", ".xib", ".pbxproj", ".entitlements", ".xcconfig",
    ".srt", ".vtt", ".sbv",
}

# Convertible binary extensions (need processing)
CONVERT_EXTS = {
    ".pdf", ".docx", ".xlsx", ".pptx", ".doc", ".xls", ".ppt",
    ".pages", ".key", ".numbers", ".rtf",
    ".png", ".jpg", ".jpeg", ".gif", ".tiff", ".bmp", ".webp", ".ico",
    ".heic", ".heif",
    ".zip", ".tar", ".gz", ".tgz", ".bz2", ".xz", ".7z", ".ipa", ".jar",
    ".sqlite", ".db", ".ipynb", ".plist", ".epub",
    ".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg",
    ".mp4", ".mov", ".avi", ".mkv",
    ".xcodeproj", ".xcworkspace",
}

DEFAULT_MAX_FILES = 200
DEFAULT_MAX_SIZE_MB = 50


def _estimate_tokens(path: Path) -> int:
    try:
        size = path.stat().st_size
        ext = path.suffix.lower()
        if ext in TEXT_EXTS:
            return max(1, size // 4)       # ~4 bytes per token for text
        elif ext in CONVERT_EXTS:
            return max(1, size // 20)      # rough estimate for binary → text conversion
        return max(1, size // 8)
    except OSError:
        return 0


def _should_skip(path: Path) -> bool:
    for part in path.parts:
        if part in SKIP_DIRS:
            return True
    if path.suffix.lower() in SKIP_EXTENSIONS:
        return True
    if path.name.startswith(".") and path.name not in {".env", ".gitignore", ".editorconfig"}:
        return True
    try:
        if path.stat().st_size > 100 * 1024 * 1024:  # skip files > 100MB
            return True
    except OSError:
        return True
    return False


def _file_category(path: Path) -> str:
    ext = path.suffix.lower()
    if ext in TEXT_EXTS:
        return "text"
    if ext in CONVERT_EXTS:
        return "convert"
    # Try reading first bytes to detect text
    try:
        with open(path, "rb") as f:
            chunk = f.read(512)
        if b"\x00" not in chunk:
            return "text"
    except OSError:
        pass
    return "binary"


def inventory(root: Path, max_files: int = DEFAULT_MAX_FILES,
              max_size_mb: float = DEFAULT_MAX_SIZE_MB) -> dict:
    """Walk root recursively, return structured inventory for reading plan."""
    all_files: list[dict] = []
    by_dir: dict[str, list[dict]] = {}
    total_tokens = 0
    skipped_count = 0
    binary_count = 0

    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)

        if _should_skip(path):
            skipped_count += 1
            continue

        cat = _file_category(path)
        if cat == "binary":
            binary_count += 1
            continue

        try:
            size = path.stat().st_size
        except OSError:
            continue

        tokens = _estimate_tokens(path)
        total_tokens += tokens

        entry = {
            "path": str(rel),
            "abs_path": str(path),
            "category": cat,
            "ext": path.suffix.lower(),
            "size_bytes": size,
            "tokens_est": tokens,
        }
        all_files.append(entry)

        # Group by immediate subdirectory under root
        parts = rel.parts
        dir_key = parts[0] if len(parts) > 1 else "."
        by_dir.setdefault(dir_key, []).append(entry)

    # Sort: text files first (faster), then convertible
    all_files.sort(key=lambda f: (f["category"] == "convert", f["path"]))

    # Truncation plan
    truncated = False
    if len(all_files) > max_files:
        truncated = True
        all_files = all_files[:max_files]

    total_size_mb = sum(f["size_bytes"] for f in all_files) / 1_048_576
    over_size = total_size_mb > max_size_mb

    return {
        "root": str(root),
        "total_files": len(all_files),
        "total_tokens_est": total_tokens,
        "total_size_mb": round(total_size_mb, 2),
        "skipped_hidden_binary": skipped_count + binary_count,
        "truncated": truncated,
        "over_size_limit": over_size,
        "directories": sorted(by_dir.keys()),
        "files": all_files,
        "by_dir": {
            k: {
                "file_count": len(v),
                "tokens_est": sum(f["tokens_est"] for f in v),
                "files": v,
            }
            for k, v in sorted(by_dir.items())
        },
    }


def tree(root: Path, max_depth: int = 4, max_files_per_dir: int = 10) -> str:
    """Render a compact directory tree as text."""
    lines = [f"{root.name}/"]

    def _walk(path: Path, prefix: str, depth: int) -> None:
        if depth > max_depth:
            return
        try:
            entries = sorted(path.iterdir(), key=lambda p: (p.is_file(), p.name))
        except PermissionError:
            return

        dirs = [e for e in entries if e.is_dir() and e.name not in SKIP_DIRS
                and not e.name.startswith(".")]
        files = [e for e in entries if e.is_file()
                 and not _should_skip(e) and _file_category(e) != "binary"]

        all_visible = dirs + files[:max_files_per_dir]
        if len(files) > max_files_per_dir:
            overflow = len(files) - max_files_per_dir
        else:
            overflow = 0

        for i, entry in enumerate(all_visible):
            is_last = (i == len(all_visible) - 1) and overflow == 0
            connector = "└── " if is_last else "├── "
            child_prefix = prefix + ("    " if is_last else "│   ")

            if entry.is_dir():
                lines.append(f"{prefix}{connector}{entry.name}/")
                _walk(entry, child_prefix, depth + 1)
            else:
                try:
                    size = entry.stat().st_size
                    size_str = f" ({size/1024:.0f}KB)" if size > 1024 else f" ({size}B)"
                except OSError:
                    size_str = ""
                lines.append(f"{prefix}{connector}{entry.name}{size_str}")

        if overflow > 0:
            lines.append(f"{prefix}    ... and {overflow} more files")

    _walk(root, "", 0)
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Directory inventory for /reader")
    sub = parser.add_subparsers(dest="cmd")

    p_inv = sub.add_parser("inventory", help="Generate reading plan JSON")
    p_inv.add_argument("dir")
    p_inv.add_argument("--max-files", type=int, default=DEFAULT_MAX_FILES)
    p_inv.add_argument("--max-size-mb", type=float, default=DEFAULT_MAX_SIZE_MB)

    p_tree = sub.add_parser("tree", help="Print directory tree")
    p_tree.add_argument("dir")
    p_tree.add_argument("--depth", type=int, default=4)

    args = parser.parse_args()

    if args.cmd == "inventory":
        root = Path(args.dir).resolve()
        if not root.exists():
            print(json.dumps({"error": f"Not found: {root}"}))
            return 1
        if not root.is_dir():
            print(json.dumps({"error": f"Not a directory: {root}"}))
            return 1
        result = inventory(root, args.max_files, args.max_size_mb)
        print(json.dumps(result, indent=2))

    elif args.cmd == "tree":
        root = Path(args.dir).resolve()
        if not root.is_dir():
            print(f"Not a directory: {root}", file=sys.stderr)
            return 1
        print(tree(root, max_depth=args.depth))

    else:
        parser.print_help()
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
