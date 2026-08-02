"""Config load/save for the knowledge index.

A simple JSON file at `<workspace>/.claude/knowledge/config.json`. Defaults are
returned for missing keys, so partial configs work.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

DEFAULT_CONFIG: dict = {
    "version": 1,
    "embedding_model": "all-MiniLM-L6-v2",
    "embedding_dim": 384,
    "chunk_size": 1000,
    "chunk_overlap": 200,
    "min_chunk_size": 50,
    "max_file_size_kb": 500,
    "default_glob": [
        "**/*.py",
        "**/*.rs",
        "**/*.ts",
        "**/*.tsx",
        "**/*.js",
        "**/*.jsx",
        "**/*.go",
        "**/*.java",
        "**/*.c",
        "**/*.cpp",
        "**/*.h",
        "**/*.hpp",
        "**/*.md",
        "**/*.mdx",
        "**/*.sql",
        "**/*.toml",
        "**/*.yaml",
        "**/*.yml",
        "**/*.json",
    ],
    "search_top_k": 10,
    "rrf_k": 60,
}


@dataclass
class Config:
    version: int = 1
    embedding_model: str = "all-MiniLM-L6-v2"
    embedding_dim: int = 384
    chunk_size: int = 1000
    chunk_overlap: int = 200
    min_chunk_size: int = 50
    max_file_size_kb: int = 500
    default_glob: list = field(default_factory=lambda: list(DEFAULT_CONFIG["default_glob"]))
    search_top_k: int = 10
    rrf_k: int = 60


def config_path(workspace: Path) -> Path:
    return workspace / ".claude" / "knowledge" / "config.json"


def load(workspace: Path) -> Config:
    """Load config from disk. Returns defaults if file is missing or invalid.

    Missing keys are filled from defaults. Unknown keys are kept in the dict
    but not surfaced (so future config additions don't break old versions).
    """
    p = config_path(workspace)
    if not p.exists():
        return Config()
    try:
        with p.open() as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return Config()
    merged = {**DEFAULT_CONFIG, **data}
    return Config(**{k: v for k, v in merged.items() if k in DEFAULT_CONFIG})


def save(workspace: Path, cfg: Config) -> None:
    p = config_path(workspace)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w") as f:
        json.dump(asdict(cfg), f, indent=2, sort_keys=True)
