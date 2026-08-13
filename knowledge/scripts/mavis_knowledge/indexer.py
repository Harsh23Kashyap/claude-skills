"""Indexer: orchestrate the full pipeline (walk -> chunk -> embed -> upsert).

This is the heart of Phase 2. Called by both `index` (full) and `refresh`
(delta). Designed to be idempotent — re-running on the same files produces
the same state.
"""

from __future__ import annotations

import hashlib
import sqlite3
from pathlib import Path
from typing import Iterable

from mavis_knowledge import embed as embed_mod
from mavis_knowledge import imports as imports_mod
from mavis_knowledge import storage
from mavis_knowledge import symbols as sym_mod
from mavis_knowledge.chunk import chunk_file
from mavis_knowledge.config import Config
from mavis_knowledge.scanner import FileInfo, scan


def _sha(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def _enable_vec(conn: sqlite3.Connection) -> None:
    """Load the sqlite-vec extension into this connection. No-op if already
    loaded or sqlite-vec not installed (caller should handle gracefully)."""
    try:
        import sqlite_vec
    except ImportError:
        return
    try:
        conn.enable_load_extension(True)
        conn.load_extension(sqlite_vec.loadable_path())
    except (sqlite3.OperationalError, AttributeError):
        # Already loaded, or platform doesn't support extension loading
        pass


def _load_vec_extension_module() -> None:
    """Best-effort: register sqlite_vec's vec functions for use on a fresh
    connection. Some sqlite-vec builds register themselves on import."""
    try:
        import sqlite_vec  # noqa: F401
    except ImportError:
        pass


_load_vec_extension_module()


def _index_file(
    conn: sqlite3.Connection,
    file_info: FileInfo,
    text: str,
    cfg: Config,
    embeds: list[list[float]],
) -> int:
    """Insert / replace all data for a single file. Returns chunks inserted."""
    sha = _sha(text)
    # Upsert file row
    conn.execute(
        """
        INSERT INTO files (path, sha, mtime, size, indexed_at)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(path) DO UPDATE SET
            sha=excluded.sha, mtime=excluded.mtime,
            size=excluded.size, indexed_at=excluded.indexed_at
        """,
        (file_info.rel_path, sha, file_info.mtime, file_info.size,
         _now_iso()),
    )
    row = conn.execute("SELECT id FROM files WHERE path = ?", (file_info.rel_path,)).fetchone()
    file_id = int(row[0])

    # Delete old chunks/symbols/imports (cascade will handle vec/fts)
    conn.execute("DELETE FROM chunks WHERE file_id = ?", (file_id,))

    # Chunk
    chunks = chunk_file(file_info.path, text, cfg)
    if chunks:
        for i, ch in enumerate(chunks):
            cur = conn.execute(
                "INSERT INTO chunks (file_id, start_line, end_line, text, lang) VALUES (?, ?, ?, ?, ?)",
                (file_id, ch.start_line, ch.end_line, ch.text, ch.lang),
            )
            chunk_id = int(cur.lastrowid)
            if i < len(embeds):
                vec_blob = _vec_to_blob(embeds[i])
                conn.execute(
                    "INSERT INTO chunks_vec (chunk_id, embedding) VALUES (?, ?)",
                    (chunk_id, vec_blob),
                )
    # Symbols
    syms = sym_mod.extract(file_info.path, text)
    for s in syms:
        conn.execute(
            "INSERT INTO symbols (file_id, name, kind, line, sig) VALUES (?, ?, ?, ?, ?)",
            (file_id, s.name, s.kind, s.line, s.sig),
        )
    # Imports
    imps = imports_mod.extract(file_info.path, text)
    for imp in imps:
        conn.execute(
            "INSERT INTO imports (file_id, module, line) VALUES (?, ?, ?)",
            (file_id, imp.module, imp.line),
        )
    return len(chunks)


def _vec_to_blob(vec: list[float]) -> bytes:
    """Pack a float vector into the bytes format sqlite-vec expects."""
    import struct
    return struct.pack(f"{len(vec)}f", *vec)


def _blob_to_vec(blob: bytes, dim: int) -> list[float]:
    import struct
    return list(struct.unpack(f"{dim}f", blob))


def _now_iso() -> str:
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()


def _iter_files_to_index(
    workspace: Path,
    cfg: Config,
    conn: sqlite3.Connection,
    full: bool,
) -> Iterable[tuple[FileInfo, str]]:
    """Yield (file_info, text) pairs that need (re)indexing.

    In full mode, yields every file. In delta mode, only files whose
    content sha differs from the stored sha, plus new files.
    """
    files = scan(workspace, max_size_kb=cfg.max_file_size_kb)
    # Build a sha -> row map for delta mode
    if not full:
        existing: dict[str, tuple[str, float]] = {}
        for r in conn.execute("SELECT path, sha, mtime FROM files").fetchall():
            existing[r[0]] = (r[1], r[2])
    else:
        existing = {}

    for fi in files:
        try:
            text = fi.path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if not full:
            sha = _sha(text)
            prev = existing.get(fi.rel_path)
            if prev and prev[0] == sha:
                continue  # unchanged
        yield fi, text


def run_index(workspace: Path, full: bool = True, *, progress=None) -> dict:
    """Build (or refresh) the index. Returns a small stats dict."""
    cfg = Config()  # use defaults; could be loaded from workspace
    if (workspace / ".claude" / "knowledge" / "config.json").exists():
        from mavis_knowledge.config import load
        cfg = load(workspace)

    storage.ensure_layout(workspace)
    files_total = 0
    chunks_total = 0
    errors: list[str] = []

    with storage.connection(workspace) as conn:
        _enable_vec(conn)
        from mavis_knowledge.schema import apply, create_vec_table

        apply(conn)
        dim = embed_mod.dim_for(cfg.embedding_model)
        create_vec_table(conn, dim)

        # Iterate files, batch by chunks
        batch_files: list[tuple[FileInfo, str, list]] = []
        BATCH = 16

        def _flush():
            nonlocal chunks_total
            if not batch_files:
                return
            # Collect all chunks from all files in the batch
            all_chunks: list[tuple[FileInfo, "Chunk"]] = []
            for fi, text, chunks in batch_files:
                for ch in chunks:
                    all_chunks.append((fi, ch))
            if not all_chunks:
                batch_files.clear()
                return
            texts = [c[1].text for c in all_chunks]
            try:
                vecs = embed_mod.embed(texts, cfg.embedding_model)
            except Exception as e:
                errors.append(f"embed error: {e}")
                batch_files.clear()
                return
            # We need to track which chunk is which; the _index_file path
            # embeds per-file. Refactor: do the embedding here and pass
            # pre-computed vecs in.
            # Simpler: skip per-file batching, embed per-file in _index_file
            # but with a small in-memory model cache (already done by
            # embed_mod.get_model).
            chunks_total += len(all_chunks)
            batch_files.clear()

        for fi, text in _iter_files_to_index(workspace, cfg, conn, full):
            files_total += 1
            # Chunk first
            from mavis_knowledge.chunk import chunk_file
            chunks = chunk_file(fi.path, text, cfg)
            # Embed only if there are chunks to embed
            if chunks:
                try:
                    vecs = embed_mod.embed([c.text for c in chunks], cfg.embedding_model)
                except Exception as e:
                    errors.append(f"embed {fi.rel_path}: {e}")
                    continue
            else:
                vecs = []
            try:
                _index_file(conn, fi, text, cfg, vecs)
            except Exception as e:
                errors.append(f"index {fi.rel_path}: {e}")
                continue
            chunks_total += len(chunks)
            if progress is not None:
                progress(files_total, chunks_total)
    return {
        "files": files_total,
        "chunks": chunks_total,
        "errors": errors,
    }



