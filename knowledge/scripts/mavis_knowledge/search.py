"""Hybrid search: combine vector cosine + FTS5 BM25 with reciprocal rank fusion.

Returns a ranked list of (chunk_id, file_path, start_line, end_line, text, score).
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path

from mavis_knowledge import embed as embed_mod
from mavis_knowledge import storage
from mavis_knowledge.config import Config


@dataclass
class Hit:
    chunk_id: int
    file: str
    start_line: int
    end_line: int
    text: str
    score: float


def _enable_vec(conn: sqlite3.Connection) -> None:
    try:
        import sqlite_vec
        conn.enable_load_extension(True)
        conn.load_extension(sqlite_vec.loadable_path())
    except (ImportError, sqlite3.OperationalError, AttributeError):
        pass


def _vec_search(
    conn: sqlite3.Connection, query_vec: list[float], top_k: int
) -> list[tuple[int, float]]:
    """Return [(chunk_id, distance), ...] from sqlite-vec."""
    import struct
    blob = struct.pack(f"{len(query_vec)}f", *query_vec)
    try:
        rows = conn.execute(
            """
            SELECT chunk_id, distance
            FROM chunks_vec
            WHERE embedding MATCH ?
            ORDER BY distance
            LIMIT ?
            """,
            (blob, top_k),
        ).fetchall()
    except sqlite3.OperationalError as e:
        # No vector table or wrong schema — return empty
        return []
    return [(int(r[0]), float(r[1])) for r in rows]


def _fts_search(
    conn: sqlite3.Connection, query: str, top_k: int
) -> list[tuple[int, float]]:
    """Return [(chunk_id, bm25_score), ...] from FTS5."""
    try:
        rows = conn.execute(
            """
            SELECT rowid, bm25(chunks_fts) AS score
            FROM chunks_fts
            WHERE chunks_fts MATCH ?
            ORDER BY score
            LIMIT ?
            """,
            (query, top_k),
        ).fetchall()
    except sqlite3.OperationalError:
        return []
    return [(int(r[0]), float(r[1])) for r in rows]


def _reciprocal_rank_fusion(
    vec_results: list[tuple[int, float]],
    fts_results: list[tuple[int, float]],
    k: int = 60,
) -> list[tuple[int, float]]:
    """Reciprocal Rank Fusion. RRF score = sum(1 / (k + rank)).
    We use the ranking order, not the raw scores.
    """
    scores: dict[int, float] = {}
    for rank, (chunk_id, _) in enumerate(vec_results, start=1):
        scores[chunk_id] = scores.get(chunk_id, 0.0) + 1.0 / (k + rank)
    for rank, (chunk_id, _) in enumerate(fts_results, start=1):
        scores[chunk_id] = scores.get(chunk_id, 0.0) + 1.0 / (k + rank)
    out = sorted(scores.items(), key=lambda x: -x[1])
    return out


def search(workspace: Path, query: str, top_k: int = 10) -> list[Hit]:
    """Hybrid search. Returns up to `top_k` hits, ranked by RRF."""
    cfg = Config()
    if (workspace / ".claude" / "knowledge" / "config.json").exists():
        from mavis_knowledge.config import load
        cfg = load(workspace)

    storage.ensure_layout(workspace)

    # Embed the query
    try:
        query_vec = embed_mod.embed_one(query, cfg.embedding_model)
    except Exception:
        query_vec = []

    with storage.connection(workspace) as conn:
        _enable_vec(conn)
        vec_results = _vec_search(conn, query_vec, top_k * 2) if query_vec else []
        fts_results = _fts_search(conn, query, top_k * 2)

    fused = _reciprocal_rank_fusion(vec_results, fts_results, cfg.rrf_k)
    fused = fused[:top_k]
    if not fused:
        return []
    ids = [chunk_id for chunk_id, _ in fused]
    score_by_id = {cid: sc for cid, sc in fused}
    # Fetch metadata
    with storage.connection(workspace) as conn:
        placeholders = ",".join("?" * len(ids))
        rows = conn.execute(
            f"""
            SELECT c.id, f.path, c.start_line, c.end_line, c.text
            FROM chunks c JOIN files f ON c.file_id = f.id
            WHERE c.id IN ({placeholders})
            """,
            ids,
        ).fetchall()
    out: list[Hit] = []
    for row in rows:
        out.append(
            Hit(
                chunk_id=int(row[0]),
                file=str(row[1]),
                start_line=int(row[2]),
                end_line=int(row[3]),
                text=str(row[4]),
                score=float(score_by_id.get(int(row[0]), 0.0)),
            )
        )
    # Re-order by RRF score
    out.sort(key=lambda h: -score_by_id.get(h.chunk_id, 0.0))
    return out


def run_search(query: str, top_k: int, workspace: str | None) -> int:
    from rich.console import Console
    from rich.table import Table

    ws = Path(workspace) if workspace else Path.cwd()
    ws = ws.resolve()
    Console().print(f"Searching: [bold]{query}[/bold] in {ws}")
    hits = search(ws, query, top_k=top_k)
    if not hits:
        Console().print("[yellow]No results. Is the index built? Try [bold]mavis-knowledge index[/bold].[/yellow]")
        return 0
    t = Table(show_header=True, header_style="bold")
    t.add_column("score", justify="right", style="cyan")
    t.add_column("file", style="green")
    t.add_column("lines", justify="right")
    t.add_column("snippet", style="dim")
    for h in hits:
        snippet = h.text[:200].replace("\n", " ")
        if len(h.text) > 200:
            snippet += "..."
        t.add_row(f"{h.score:.4f}", h.file, f"{h.start_line}-{h.end_line}", snippet)
    Console().print(t)
    return 0



