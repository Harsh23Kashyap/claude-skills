#!/usr/bin/env python3
"""reader-store.py — SQLite store for /reader --deep and --index modes.

Context isolation: each document gets its own DB file (path includes file hash).
No cross-document contamination by design.

Usage:
  python3 reader-store.py init --db /tmp/reader-deep-abc123.sqlite
  python3 reader-store.py stats --db /path/to/db.sqlite
  python3 reader-store.py search "query" --db /path/to/db.sqlite [--mode pdf|code]
  python3 reader-store.py export --db /path/to/db.sqlite [--out memories.json]
  python3 reader-store.py gc --db /path/to/db.sqlite
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
import uuid
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

SCHEMA_SQL = """
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    path TEXT NOT NULL UNIQUE,
    filename TEXT NOT NULL,
    file_hash TEXT NOT NULL,
    file_type TEXT NOT NULL,
    page_count INTEGER,
    line_count INTEGER,
    toc_json TEXT,
    indexed_at TEXT DEFAULT (datetime('now')),
    metadata_json TEXT
);

CREATE TABLE IF NOT EXISTS chunks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    chunk_index INTEGER NOT NULL,
    chunk_type TEXT NOT NULL,
    title TEXT,
    content TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    start_page INTEGER,
    end_page INTEGER,
    start_line INTEGER,
    end_line INTEGER,
    token_count_approx INTEGER,
    parent_chunk_id INTEGER REFERENCES chunks(id),
    UNIQUE(document_id, chunk_index)
);

CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(
    title, content,
    content=chunks, content_rowid=rowid,
    tokenize='porter unicode61'
);
CREATE TRIGGER IF NOT EXISTS chunks_fts_ai AFTER INSERT ON chunks BEGIN
    INSERT INTO chunks_fts(rowid,title,content) VALUES(new.rowid,new.title,new.content);
END;
CREATE TRIGGER IF NOT EXISTS chunks_fts_ad AFTER DELETE ON chunks BEGIN
    INSERT INTO chunks_fts(chunks_fts,rowid,title,content) VALUES('delete',old.rowid,old.title,old.content);
END;
CREATE TRIGGER IF NOT EXISTS chunks_fts_au AFTER UPDATE ON chunks BEGIN
    INSERT INTO chunks_fts(chunks_fts,rowid,title,content) VALUES('delete',old.rowid,old.title,old.content);
    INSERT INTO chunks_fts(rowid,title,content) VALUES(new.rowid,new.title,new.content);
END;

CREATE TABLE IF NOT EXISTS memories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chunk_id INTEGER NOT NULL REFERENCES chunks(id) ON DELETE CASCADE,
    memory_type TEXT NOT NULL,
    content TEXT NOT NULL,
    importance TEXT NOT NULL DEFAULT 'MEDIUM',
    confidence REAL NOT NULL DEFAULT 0.8,
    source_pages TEXT,
    source_section TEXT,
    tags_json TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts USING fts5(
    content, source_section, tags_json,
    content=memories, content_rowid=rowid,
    tokenize='porter unicode61'
);
CREATE TRIGGER IF NOT EXISTS memories_fts_ai AFTER INSERT ON memories BEGIN
    INSERT INTO memories_fts(rowid,content,source_section,tags_json)
    VALUES(new.rowid,new.content,new.source_section,new.tags_json);
END;
CREATE TRIGGER IF NOT EXISTS memories_fts_ad AFTER DELETE ON memories BEGIN
    INSERT INTO memories_fts(memories_fts,rowid,content,source_section,tags_json)
    VALUES('delete',old.rowid,old.content,old.source_section,old.tags_json);
END;

CREATE TABLE IF NOT EXISTS evidence (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    memory_id INTEGER NOT NULL REFERENCES memories(id) ON DELETE CASCADE,
    chunk_id INTEGER NOT NULL REFERENCES chunks(id) ON DELETE CASCADE,
    quote TEXT NOT NULL,
    page_number INTEGER,
    line_start INTEGER,
    line_end INTEGER,
    context_before TEXT,
    context_after TEXT
);

CREATE TABLE IF NOT EXISTS relationships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_chunk_id INTEGER NOT NULL REFERENCES chunks(id) ON DELETE CASCADE,
    target_chunk_id INTEGER REFERENCES chunks(id) ON DELETE SET NULL,
    rel_type TEXT NOT NULL,
    target_raw TEXT,
    confidence REAL DEFAULT 1.0
);

CREATE TABLE IF NOT EXISTS symbols (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chunk_id INTEGER NOT NULL REFERENCES chunks(id) ON DELETE CASCADE,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    qualified_name TEXT,
    kind TEXT NOT NULL,
    language TEXT NOT NULL,
    line_start INTEGER NOT NULL,
    line_end INTEGER NOT NULL,
    signature TEXT,
    docstring TEXT,
    visibility TEXT,
    is_entry_point INTEGER DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_symbols_name ON symbols(name);
CREATE INDEX IF NOT EXISTS idx_symbols_kind ON symbols(kind);

CREATE VIRTUAL TABLE IF NOT EXISTS symbols_fts USING fts5(
    name, qualified_name, signature, docstring,
    content=symbols, content_rowid=rowid,
    tokenize='porter unicode61'
);
CREATE TRIGGER IF NOT EXISTS symbols_fts_ai AFTER INSERT ON symbols BEGIN
    INSERT INTO symbols_fts(rowid,name,qualified_name,signature,docstring)
    VALUES(new.rowid,new.name,new.qualified_name,new.signature,new.docstring);
END;
CREATE TRIGGER IF NOT EXISTS symbols_fts_ad AFTER DELETE ON symbols BEGIN
    INSERT INTO symbols_fts(symbols_fts,rowid,name,qualified_name,signature,docstring)
    VALUES('delete',old.rowid,old.name,old.qualified_name,old.signature,old.docstring);
END;

CREATE TABLE IF NOT EXISTS call_edges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    caller_symbol_id INTEGER NOT NULL REFERENCES symbols(id) ON DELETE CASCADE,
    callee_name TEXT NOT NULL,
    callee_symbol_id INTEGER REFERENCES symbols(id) ON DELETE SET NULL,
    call_line INTEGER,
    call_type TEXT DEFAULT 'call'
);
CREATE INDEX IF NOT EXISTS idx_call_edges_caller ON call_edges(caller_symbol_id);
CREATE INDEX IF NOT EXISTS idx_call_edges_callee ON call_edges(callee_symbol_id);
CREATE INDEX IF NOT EXISTS idx_call_edges_name ON call_edges(callee_name);

CREATE TABLE IF NOT EXISTS qa_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    cited_chunk_ids TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_qa_session ON qa_history(session_id, document_id);
"""


def _hash(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]


class MemoryStore:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA_SQL)
        self.conn.commit()

    # ── Documents ──────────────────────────────────────────────────────────

    def add_document(self, path: str, file_type: str, file_hash: str,
                     page_count: int | None = None, line_count: int | None = None,
                     toc: list | None = None, metadata: dict | None = None) -> int:
        # Use UPSERT semantics that preserve the existing row id on conflict,
        # so re-indexing the same path returns the SAME id and any chunks
        # already created in this transaction stay linked.
        cur = self.conn.execute(
            "INSERT INTO documents(path,filename,file_hash,file_type,"
            "page_count,line_count,toc_json,metadata_json) VALUES(?,?,?,?,?,?,?,?) "
            "ON CONFLICT(path) DO UPDATE SET "
            "file_hash=excluded.file_hash, file_type=excluded.file_type, "
            "line_count=excluded.line_count, indexed_at=datetime('now')",
            (path, Path(path).name, file_hash, file_type, page_count, line_count,
             json.dumps(toc) if toc else None,
             json.dumps(metadata) if metadata else None),
        )
        if cur.lastrowid:
            doc_id = cur.lastrowid
        else:
            row = self.conn.execute(
                "SELECT id FROM documents WHERE path=?", (path,)
            ).fetchone()
            doc_id = row["id"]
        self.conn.commit()
        return doc_id

    def document_exists(self, path: str, file_hash: str) -> bool:
        row = self.conn.execute(
            "SELECT id FROM documents WHERE path=? AND file_hash=?", (path, file_hash)
        ).fetchone()
        return row is not None

    def get_document(self, document_id: int) -> dict | None:
        row = self.conn.execute("SELECT * FROM documents WHERE id=?", (document_id,)).fetchone()
        return dict(row) if row else None

    # ── Chunks ─────────────────────────────────────────────────────────────

    def add_chunks(self, document_id: int, chunks: list[dict]) -> list[int]:
        ids = []
        for i, c in enumerate(chunks):
            cur = self.conn.execute(
                "INSERT OR IGNORE INTO chunks(document_id,chunk_index,chunk_type,title,"
                "content,content_hash,start_page,end_page,start_line,end_line,token_count_approx)"
                " VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                (document_id, c.get("chunk_index", i), c.get("chunk_type", "page_window"),
                 c.get("title"), c["content"], _hash(c["content"]),
                 c.get("start_page"), c.get("end_page"),
                 c.get("start_line"), c.get("end_line"),
                 c.get("token_count_approx", len(c["content"]) // 4)),
            )
            ids.append(cur.lastrowid)
        self.conn.commit()
        return ids

    def get_chunks(self, document_id: int) -> list[dict]:
        rows = self.conn.execute(
            "SELECT * FROM chunks WHERE document_id=? ORDER BY chunk_index", (document_id,)
        ).fetchall()
        return [dict(r) for r in rows]

    # ── Memories ───────────────────────────────────────────────────────────

    def add_memories(self, chunk_id: int, memories: list[dict]) -> list[int]:
        ids = []
        for m in memories:
            cur = self.conn.execute(
                "INSERT INTO memories(chunk_id,memory_type,content,importance,confidence,"
                "source_pages,source_section,tags_json) VALUES(?,?,?,?,?,?,?,?)",
                (chunk_id, m.get("type", "fact"), m["content"],
                 m.get("importance", "MEDIUM"), m.get("confidence", 0.8),
                 json.dumps(m.get("page_numbers", [])),
                 m.get("source_section"), json.dumps(m.get("tags", []))),
            )
            ids.append(cur.lastrowid)
            if m.get("evidence_quote"):
                self.conn.execute(
                    "INSERT INTO evidence(memory_id,chunk_id,quote,page_number) VALUES(?,?,?,?)",
                    (cur.lastrowid, chunk_id, m["evidence_quote"],
                     m.get("page_numbers", [None])[0] if m.get("page_numbers") else None),
                )
        self.conn.commit()
        return ids

    def get_memories_for_chunk(self, chunk_id: int) -> list[dict]:
        rows = self.conn.execute(
            "SELECT m.*, e.quote FROM memories m "
            "LEFT JOIN evidence e ON e.memory_id=m.id WHERE m.chunk_id=?", (chunk_id,)
        ).fetchall()
        return [dict(r) for r in rows]

    # ── Symbols (codebase) ─────────────────────────────────────────────────

    def add_symbols(self, document_id: int, chunk_id: int, symbols: list[dict]) -> list[int]:
        ids = []
        for s in symbols:
            cur = self.conn.execute(
                "INSERT INTO symbols(chunk_id,document_id,name,qualified_name,kind,language,"
                "line_start,line_end,signature,docstring,visibility,is_entry_point)"
                " VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                (chunk_id, document_id, s["name"], s.get("qualified_name"),
                 s["kind"], s["language"], s["line_start"], s["line_end"],
                 s.get("signature"), s.get("docstring"), s.get("visibility"),
                 int(s.get("is_entry_point", False))),
            )
            ids.append(cur.lastrowid)
        self.conn.commit()
        return ids

    def add_call_edges(self, edges: list[dict]) -> None:
        self.conn.executemany(
            "INSERT INTO call_edges(caller_symbol_id,callee_name,callee_symbol_id,call_line,call_type)"
            " VALUES(?,?,?,?,?)",
            [(e["caller_symbol_id"], e["callee_name"], e.get("callee_symbol_id"),
              e.get("call_line"), e.get("call_type", "call")) for e in edges],
        )
        self.conn.commit()

    def resolve_call_edges(self) -> int:
        """Link callee_name → callee_symbol_id for all unresolved edges."""
        unresolved = self.conn.execute(
            "SELECT id, callee_name FROM call_edges WHERE callee_symbol_id IS NULL"
        ).fetchall()
        resolved = 0
        for edge in unresolved:
            sym = self.conn.execute(
                "SELECT id FROM symbols WHERE name=? OR qualified_name=? LIMIT 1",
                (edge["callee_name"], edge["callee_name"])
            ).fetchone()
            if sym:
                self.conn.execute(
                    "UPDATE call_edges SET callee_symbol_id=? WHERE id=?",
                    (sym["id"], edge["id"])
                )
                resolved += 1
        self.conn.commit()
        return resolved

    # ── Q&A History ────────────────────────────────────────────────────────

    def add_qa(self, session_id: str, document_id: int, question: str,
               answer: str, cited_chunk_ids: list[int] | None = None) -> int:
        cur = self.conn.execute(
            "INSERT INTO qa_history(session_id,document_id,question,answer,cited_chunk_ids)"
            " VALUES(?,?,?,?,?)",
            (session_id, document_id, question, answer,
             json.dumps(cited_chunk_ids or [])),
        )
        self.conn.commit()
        return cur.lastrowid

    def get_recent_qa(self, session_id: str, document_id: int, limit: int = 5) -> list[dict]:
        """Return last N Q&A pairs for this session+document (context for follow-ups)."""
        rows = self.conn.execute(
            "SELECT question, answer FROM qa_history "
            "WHERE session_id=? AND document_id=? ORDER BY id DESC LIMIT ?",
            (session_id, document_id, limit),
        ).fetchall()
        return [dict(r) for r in reversed(rows)]

    # ── Search ─────────────────────────────────────────────────────────────

    def search_chunks(self, query: str, document_id: int | None = None,
                      limit: int = 20) -> list[dict]:
        safe = query.replace('"', '""')
        doc_filter = "AND c.document_id=?" if document_id else ""
        params: list = [f'"{safe}"']
        if document_id:
            params.append(document_id)
        params.append(limit)
        rows = self.conn.execute(
            f"SELECT c.*, f.rank FROM chunks_fts f "
            f"JOIN chunks c ON c.rowid=f.rowid "
            f"WHERE chunks_fts MATCH ? {doc_filter} ORDER BY f.rank LIMIT ?",
            params,
        ).fetchall()
        if not rows:
            terms = " OR ".join(safe.split())
            params[0] = terms
            rows = self.conn.execute(
                f"SELECT c.*, f.rank FROM chunks_fts f "
                f"JOIN chunks c ON c.rowid=f.rowid "
                f"WHERE chunks_fts MATCH ? {doc_filter} ORDER BY f.rank LIMIT ?",
                params,
            ).fetchall()
        return [dict(r) for r in rows]

    def search_memories(self, query: str, document_id: int | None = None,
                        limit: int = 15) -> list[dict]:
        safe = query.replace('"', '""')
        doc_filter = ""
        params: list = [f'"{safe}"']
        if document_id:
            doc_filter = "AND c.document_id=?"
            params.append(document_id)
        params.append(limit)
        rows = self.conn.execute(
            f"SELECT m.*, e.quote, c.start_page, c.end_page, c.title as chunk_title "
            f"FROM memories_fts f "
            f"JOIN memories m ON m.rowid=f.rowid "
            f"JOIN chunks c ON c.id=m.chunk_id "
            f"LEFT JOIN evidence e ON e.memory_id=m.id "
            f"WHERE memories_fts MATCH ? {doc_filter} ORDER BY f.rank LIMIT ?",
            params,
        ).fetchall()
        return [dict(r) for r in rows]

    def search_symbols(self, query: str, limit: int = 10) -> list[dict]:
        safe = query.replace('"', '""')
        rows = self.conn.execute(
            "SELECT s.*, f.rank FROM symbols_fts f JOIN symbols s ON s.rowid=f.rowid "
            "WHERE symbols_fts MATCH ? ORDER BY f.rank LIMIT ?",
            (f'"{safe}"', limit),
        ).fetchall()
        if not rows:
            rows = self.conn.execute(
                "SELECT s.*, f.rank FROM symbols_fts f JOIN symbols s ON s.rowid=f.rowid "
                "WHERE symbols_fts MATCH ? ORDER BY f.rank LIMIT ?",
                (safe, limit),
            ).fetchall()
        return [dict(r) for r in rows]

    def get_callers(self, symbol_id: int) -> list[dict]:
        rows = self.conn.execute(
            "SELECT s.*, e.call_line FROM call_edges e "
            "JOIN symbols s ON s.id=e.caller_symbol_id "
            "WHERE e.callee_symbol_id=?", (symbol_id,)
        ).fetchall()
        return [dict(r) for r in rows]

    def get_callees(self, symbol_id: int) -> list[dict]:
        rows = self.conn.execute(
            "SELECT s.name, s.qualified_name, s.kind, s.language, s.line_start, "
            "e.callee_name, e.call_line, e.callee_symbol_id "
            "FROM call_edges e LEFT JOIN symbols s ON s.id=e.callee_symbol_id "
            "WHERE e.caller_symbol_id=?", (symbol_id,)
        ).fetchall()
        return [dict(r) for r in rows]

    # ── Utility ────────────────────────────────────────────────────────────

    def get_chunk_context(self, chunk_id: int, window: int = 1) -> dict:
        row = self.conn.execute("SELECT * FROM chunks WHERE id=?", (chunk_id,)).fetchone()
        if not row:
            return {}
        chunk = dict(row)
        prev_rows = self.conn.execute(
            "SELECT id, title FROM chunks WHERE document_id=? AND chunk_index<? "
            "ORDER BY chunk_index DESC LIMIT ?",
            (chunk["document_id"], chunk["chunk_index"], window),
        ).fetchall()
        next_rows = self.conn.execute(
            "SELECT id, title FROM chunks WHERE document_id=? AND chunk_index>? "
            "ORDER BY chunk_index ASC LIMIT ?",
            (chunk["document_id"], chunk["chunk_index"], window),
        ).fetchall()
        chunk["prev_chunks"] = [dict(r) for r in prev_rows]
        chunk["next_chunks"] = [dict(r) for r in next_rows]
        return chunk

    def get_stats(self) -> dict:
        stats = {}
        for table in ("documents", "chunks", "memories", "evidence", "symbols", "call_edges", "qa_history"):
            try:
                row = self.conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()
                stats[table] = row[0]
            except Exception:
                stats[table] = 0
        return stats

    def gc(self) -> int:
        """Remove orphaned memories/evidence from deleted chunks."""
        cur = self.conn.execute(
            "DELETE FROM memories WHERE chunk_id NOT IN (SELECT id FROM chunks)"
        )
        removed = cur.rowcount
        self.conn.commit()
        return removed

    def export_memories(self, document_id: int | None = None) -> list[dict]:
        filter_sql = "WHERE m.chunk_id IN (SELECT id FROM chunks WHERE document_id=?)" if document_id else ""
        params = (document_id,) if document_id else ()
        rows = self.conn.execute(
            f"SELECT m.*, e.quote, c.title as section FROM memories m "
            f"LEFT JOIN evidence e ON e.memory_id=m.id "
            f"JOIN chunks c ON c.id=m.chunk_id {filter_sql}",
            params,
        ).fetchall()
        return [dict(r) for r in rows]

    def close(self) -> None:
        self.conn.close()

    def __enter__(self): return self
    def __exit__(self, *_): self.close()


# ── DB path helpers ────────────────────────────────────────────────────────

def db_path_for_pdf(pdf_path: str, persist: bool = False) -> str:
    h = hashlib.sha256(Path(pdf_path).resolve().as_posix().encode()).hexdigest()[:8]
    stem = Path(pdf_path).stem
    if persist:
        index_dir = Path(pdf_path).parent / ".reader-index"
        index_dir.mkdir(exist_ok=True)
        return str(index_dir / f"{stem}-{h}.sqlite")
    return f"/tmp/reader-deep-{h}.sqlite"


def db_path_for_codebase(dir_path: str) -> str:
    h = hashlib.sha256(Path(dir_path).resolve().as_posix().encode()).hexdigest()[:8]
    index_dir = Path(dir_path) / ".reader-index"
    index_dir.mkdir(exist_ok=True)
    return str(index_dir / f"codebase-{h}.sqlite")


def new_session_id() -> str:
    return str(uuid.uuid4())


# ── CLI ───────────────────────────────────────────────────────────────────

def main() -> int:
    parser = argparse.ArgumentParser(description="Reader skill SQLite store")
    sub = parser.add_subparsers(dest="cmd")

    p_init = sub.add_parser("init", help="Initialize database schema")
    p_init.add_argument("--db", required=True)

    p_stats = sub.add_parser("stats", help="Show table counts")
    p_stats.add_argument("--db", required=True)

    p_search = sub.add_parser("search", help="FTS5 search")
    p_search.add_argument("query")
    p_search.add_argument("--db", required=True)
    p_search.add_argument("--mode", choices=["pdf", "code"], default="pdf")
    p_search.add_argument("--limit", type=int, default=10)

    p_export = sub.add_parser("export", help="Export memories as JSON")
    p_export.add_argument("--db", required=True)
    p_export.add_argument("--out", help="Output file (default: stdout)")

    p_gc = sub.add_parser("gc", help="Remove orphaned records")
    p_gc.add_argument("--db", required=True)

    args = parser.parse_args()

    if args.cmd == "init":
        with MemoryStore(args.db):
            print(f"Initialized: {args.db}")

    elif args.cmd == "stats":
        with MemoryStore(args.db) as store:
            stats = store.get_stats()
            for k, v in stats.items():
                print(f"  {k:<16} {v:>6}")

    elif args.cmd == "search":
        with MemoryStore(args.db) as store:
            if args.mode == "code":
                results = store.search_symbols(args.query, limit=args.limit)
                print(json.dumps(results, indent=2))
            else:
                chunks = store.search_chunks(args.query, limit=args.limit)
                memories = store.search_memories(args.query, limit=args.limit)
                print(json.dumps({"chunks": chunks, "memories": memories}, indent=2))

    elif args.cmd == "export":
        with MemoryStore(args.db) as store:
            data = store.export_memories()
            out = json.dumps(data, indent=2)
            if args.out:
                Path(args.out).write_text(out)
                print(f"Exported {len(data)} memories to {args.out}")
            else:
                print(out)

    elif args.cmd == "gc":
        with MemoryStore(args.db) as store:
            removed = store.gc()
            print(f"Removed {removed} orphaned records")

    else:
        parser.print_help()
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())


<!-- BEGIN OFFICE ADDITIONS office:/Users/harshkashyap/Downloads/skills @ 2026-08-13 (reader-store.py) -->
            "INSERT OR REPLACE INTO documents(path,filename,file_hash,file_type,"
            "page_count,line_count,toc_json,metadata_json) VALUES(?,?,?,?,?,?,?,?)",
        return cur.lastrowid
<!-- END OFFICE ADDITIONS -->
