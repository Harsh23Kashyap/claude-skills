#!/usr/bin/env python3
"""reader-retrieval.py — Query engine for /reader --query and --trace modes.

Three retrieval paths merged with Reciprocal Rank Fusion:
  A: chunks_fts BM25  (raw content match)
  B: memories_fts BM25 (extracted facts — higher signal)
  C: symbols_fts + call_edges (codebase: exact symbol + graph expansion)

Context isolation: all queries are scoped to a single document_id.

Usage:
  python3 reader-retrieval.py query "what are the timers?" --db /tmp/reader-abc.sqlite
  python3 reader-retrieval.py query "authentication" --db proj/.reader-index/codebase.sqlite --mode code
  python3 reader-retrieval.py trace "authenticate" --db proj/.reader-index/codebase.sqlite
  python3 reader-retrieval.py define "TTI" --db /tmp/reader-abc.sqlite
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))
from reader_store import MemoryStore


# ── Data classes ───────────────────────────────────────────────────────────

@dataclass
class ScoredResult:
    chunk_id: int
    score: float
    source: str          # which retrieval path produced this
    rank_in_path: int
    content: str = ""
    title: str = ""
    start_page: int | None = None
    end_page: int | None = None
    start_line: int | None = None
    end_line: int | None = None
    source_file: str = ""
    memories: list[str] = field(default_factory=list)
    evidence: list[str] = field(default_factory=list)


@dataclass
class RetrievalResult:
    chunk_id: int
    score: float
    citation: str
    content: str
    title: str
    source_file: str
    memories: list[str]
    evidence: list[str]
    context: str         # prev/next chunk titles for orientation


@dataclass
class TraceResult:
    target: dict
    callers: list[dict]
    callees: list[dict]
    call_chains: list[list[str]]
    depth_reached: int


# ── Retriever ──────────────────────────────────────────────────────────────

class Retriever:
    # RRF weights per path
    WEIGHTS = {
        "title_exact": 2.0,
        "memories_fts": 1.5,
        "chunks_fts": 1.0,
        "symbols_fts": 1.2,
        "graph_expand": 0.8,
    }

    def __init__(self, db_path: str, mode: str = "pdf",
                 document_id: int | None = None) -> None:
        self.store = MemoryStore(db_path)
        self.mode = mode
        self.document_id = document_id

    def query(self, question: str, top_k: int = 10) -> list[RetrievalResult]:
        path_results: dict[str, list[ScoredResult]] = {}

        # Path A: chunks FTS5
        chunk_hits = self.store.search_chunks(question, self.document_id, limit=20)
        path_results["chunks_fts"] = [
            ScoredResult(
                chunk_id=r["id"], score=abs(r.get("rank", -1)),
                source="chunks_fts", rank_in_path=i,
                content=r["content"], title=r.get("title", ""),
                start_page=r.get("start_page"), end_page=r.get("end_page"),
                start_line=r.get("start_line"), end_line=r.get("end_line"),
            )
            for i, r in enumerate(chunk_hits)
        ]

        # Path B: memories FTS5 (PDF mode — higher signal)
        if self.mode == "pdf":
            mem_hits = self.store.search_memories(question, self.document_id, limit=15)
            # Group by chunk_id
            by_chunk: dict[int, ScoredResult] = {}
            for i, r in enumerate(mem_hits):
                cid = r["chunk_id"]
                if cid not in by_chunk:
                    by_chunk[cid] = ScoredResult(
                        chunk_id=cid, score=abs(r.get("rank", -1)),
                        source="memories_fts", rank_in_path=i,
                        title=r.get("chunk_title", ""),
                        start_page=r.get("start_page"), end_page=r.get("end_page"),
                    )
                by_chunk[cid].memories.append(r["content"])
                if r.get("quote"):
                    by_chunk[cid].evidence.append(r["quote"])
            path_results["memories_fts"] = list(by_chunk.values())

        # Title exact match (boost if chunk title matches keywords)
        keywords = set(re.findall(r'\b\w{3,}\b', question.lower()))
        title_hits = []
        for r in path_results.get("chunks_fts", []):
            if r.title and any(kw in r.title.lower() for kw in keywords):
                title_hits.append(ScoredResult(
                    chunk_id=r.chunk_id, score=5.0,
                    source="title_exact", rank_in_path=len(title_hits),
                    content=r.content, title=r.title,
                    start_page=r.start_page, end_page=r.end_page,
                ))
        if title_hits:
            path_results["title_exact"] = title_hits

        # Path C: symbols + graph (code mode)
        if self.mode == "code":
            sym_hits = self.store.search_symbols(question, limit=10)
            sym_results = []
            for i, s in enumerate(sym_hits):
                sym_results.append(ScoredResult(
                    chunk_id=s["chunk_id"], score=abs(s.get("rank", -1)),
                    source="symbols_fts", rank_in_path=i,
                    title=f"{s['kind']} {s['name']}",
                    start_line=s["line_start"], end_line=s["line_end"],
                ))
            path_results["symbols_fts"] = sym_results

            # Graph expansion on top symbol hits
            graph_results = []
            for s in sym_hits[:3]:
                callers = self.store.get_callers(s["id"])
                for c in callers[:3]:
                    graph_results.append(ScoredResult(
                        chunk_id=c.get("chunk_id", 0), score=0.6,
                        source="graph_expand", rank_in_path=len(graph_results),
                        title=f"caller: {c.get('name', '?')}",
                        start_line=c.get("line_start"), end_line=c.get("line_end"),
                    ))
                callees = self.store.get_callees(s["id"])
                for c in callees[:3]:
                    if c.get("chunk_id"):
                        graph_results.append(ScoredResult(
                            chunk_id=c["chunk_id"], score=0.5,
                            source="graph_expand", rank_in_path=len(graph_results),
                            title=f"callee: {c.get('name') or c.get('callee_name', '?')}",
                        ))
            if graph_results:
                path_results["graph_expand"] = graph_results

        merged = self._rrf_merge(path_results)
        boosted = self._apply_boosts(merged, self.document_id)
        top = boosted[:top_k]
        return [self._finalize(r) for r in top]

    def _rrf_merge(self, paths: dict[str, list[ScoredResult]],
                   k: int = 60) -> list[ScoredResult]:
        scores: dict[int, float] = {}
        best: dict[int, ScoredResult] = {}

        for path_name, results in paths.items():
            w = self.WEIGHTS.get(path_name, 1.0)
            for rank, res in enumerate(results, 1):
                rrf = w / (k + rank)
                scores[res.chunk_id] = scores.get(res.chunk_id, 0.0) + rrf
                if res.chunk_id not in best or res.score > best[res.chunk_id].score:
                    best[res.chunk_id] = res

        # Merge memories/evidence from all paths for same chunk
        for path_results in paths.values():
            for r in path_results:
                if r.chunk_id in best:
                    target = best[r.chunk_id]
                    for m in r.memories:
                        if m not in target.memories:
                            target.memories.append(m)
                    for e in r.evidence:
                        if e not in target.evidence:
                            target.evidence.append(e)

        ranked = sorted(best.values(), key=lambda r: scores.get(r.chunk_id, 0), reverse=True)
        for r in ranked:
            r.score = scores.get(r.chunk_id, 0)
        return ranked

    def _apply_boosts(self, results: list[ScoredResult],
                      document_id: int | None) -> list[ScoredResult]:
        if not document_id:
            return results
        for r in results:
            mems = self.store.get_memories_for_chunk(r.chunk_id)
            high_count = sum(1 for m in mems if m.get("importance") == "HIGH")
            has_definition = any(m.get("memory_type") == "definition" for m in mems)
            if high_count > 0:
                r.score *= 1.3
            if has_definition:
                r.score *= 1.2
            # Boilerplate detection (title heuristic)
            if r.title and any(kw in r.title.lower()
                               for kw in ("table of contents", "copyright", "index", "appendix")):
                r.score *= 0.5
        return sorted(results, key=lambda r: r.score, reverse=True)

    def _finalize(self, r: ScoredResult) -> RetrievalResult:
        if not r.content:
            ctx = self.store.get_chunk_context(r.chunk_id, window=1)
            r.content = ctx.get("content", "")
            r.title = r.title or ctx.get("title", "")
            r.start_page = r.start_page or ctx.get("start_page")
            r.end_page = r.end_page or ctx.get("end_page")
            r.start_line = r.start_line or ctx.get("start_line")
            r.end_line = r.end_line or ctx.get("end_line")
            prev_chunks = ctx.get("prev_chunks", [])
            next_chunks = ctx.get("next_chunks", [])
            context_parts = (
                [f"← {c['title']}" for c in prev_chunks] +
                [f"→ {c['title']}" for c in next_chunks]
            )
            context = " | ".join(context_parts)
        else:
            context = ""

        doc_row = self.store.conn.execute(
            "SELECT path FROM documents d JOIN chunks c ON c.document_id=d.id WHERE c.id=?",
            (r.chunk_id,)
        ).fetchone()
        source_file = doc_row["path"] if doc_row else ""

        # Citation
        if r.start_page and r.end_page and r.start_page == r.end_page:
            citation = f"{Path(source_file).name}, page {r.start_page}"
        elif r.start_page and r.end_page:
            citation = f"{Path(source_file).name}, pages {r.start_page}–{r.end_page}"
        elif r.start_line and r.end_line:
            citation = f"{Path(source_file).name}:L{r.start_line}–{r.end_line}"
        elif r.title:
            citation = f'"{r.title}"'
        else:
            citation = source_file

        # Enrich memories from DB if not already populated
        if not r.memories:
            r.memories = [m["content"] for m in self.store.get_memories_for_chunk(r.chunk_id)[:3]]

        return RetrievalResult(
            chunk_id=r.chunk_id,
            score=round(r.score, 4),
            citation=citation,
            content=r.content[:2000],
            title=r.title,
            source_file=source_file,
            memories=r.memories[:5],
            evidence=r.evidence[:3],
            context=context,
        )

    # ── Trace mode (code) ──────────────────────────────────────────────────

    def trace_symbol(self, symbol_name: str, depth: int = 2) -> TraceResult:
        # Find target symbol
        sym_hits = self.store.search_symbols(symbol_name, limit=5)
        # Prefer exact name match
        target_sym = next((s for s in sym_hits if s["name"] == symbol_name), None)
        if not target_sym and sym_hits:
            target_sym = sym_hits[0]
        if not target_sym:
            return TraceResult(target={}, callers=[], callees=[], call_chains=[], depth_reached=0)

        callers = self.store.get_callers(target_sym["id"])
        callees = self.store.get_callees(target_sym["id"])
        chains: list[list[str]] = []

        # Simple depth-2 chain: caller → target → callee
        for caller in callers[:5]:
            chain = [caller.get("name", "?"), symbol_name]
            for callee in callees[:3]:
                chains.append(chain + [callee.get("name") or callee.get("callee_name", "?")])

        return TraceResult(
            target=dict(target_sym),
            callers=[dict(c) for c in callers],
            callees=[dict(c) for c in callees],
            call_chains=chains,
            depth_reached=min(depth, 2),
        )

    # ── Definition lookup ──────────────────────────────────────────────────

    def lookup_definition(self, term: str) -> list[dict]:
        results = self.store.search_memories(term, self.document_id, limit=10)
        defs = [r for r in results if "DEFINITION" in r.get("content", "")]
        if not defs:
            defs = results[:3]
        return defs

    def close(self) -> None:
        self.store.close()

    def __enter__(self): return self
    def __exit__(self, *_): self.close()


# ── Answer synthesis context builder ──────────────────────────────────────

def build_answer_context(results: list[RetrievalResult], doc_title: str,
                          question: str, qa_history: list[dict] | None = None) -> str:
    """
    Build the context block that SKILL.md passes to Claude for answer synthesis.
    Includes the anti-poisoning preamble and retrieved evidence.
    """
    lines = [
        f"Answer ONLY from the evidence below. Document: \"{doc_title}\".",
        "Do not use information from other documents or outside knowledge.",
        "",
    ]

    if qa_history:
        lines.append("## Prior conversation (same document, same session)")
        for qa in qa_history[-3:]:
            lines.append(f"Q: {qa['question']}")
            lines.append(f"A: {qa['answer'][:200]}...")
            lines.append("")

    lines.append(f"## Question\n{question}\n")
    lines.append("## Retrieved evidence")

    for i, r in enumerate(results, 1):
        lines.append(f"\n### Source {i}: {r.citation}")
        if r.title:
            lines.append(f"**Section:** {r.title}")
        if r.memories:
            lines.append("**Key facts:**")
            for m in r.memories:
                lines.append(f"- {m}")
        if r.evidence:
            lines.append("**Evidence quotes:**")
            for e in r.evidence:
                lines.append(f'> "{e}"')
        lines.append(f"\n**Content:**\n{r.content}")

    lines.append("\n## Instructions")
    lines.append("1. Answer the question using ONLY the evidence above.")
    lines.append("2. Cite sources as [Source N] after each claim.")
    lines.append("3. If evidence is incomplete, say what is known and what is missing.")
    lines.append("4. Do not invent details not present in the evidence.")

    return "\n".join(lines)


# ── CLI ───────────────────────────────────────────────────────────────────

def main() -> int:
    parser = argparse.ArgumentParser(description="Reader retrieval engine")
    sub = parser.add_subparsers(dest="cmd")

    p_q = sub.add_parser("query", help="Hybrid FTS5+RRF query")
    p_q.add_argument("question")
    p_q.add_argument("--db", required=True)
    p_q.add_argument("--mode", choices=["pdf", "code"], default="pdf")
    p_q.add_argument("--doc-id", type=int)
    p_q.add_argument("--top-k", type=int, default=10)
    p_q.add_argument("--context", action="store_true", help="Output answer context block")

    p_t = sub.add_parser("trace", help="Symbol call trace")
    p_t.add_argument("symbol")
    p_t.add_argument("--db", required=True)
    p_t.add_argument("--depth", type=int, default=2)

    p_d = sub.add_parser("define", help="Look up a definition")
    p_d.add_argument("term")
    p_d.add_argument("--db", required=True)
    p_d.add_argument("--doc-id", type=int)

    args = parser.parse_args()

    if args.cmd == "query":
        with Retriever(args.db, mode=args.mode, document_id=args.doc_id) as ret:
            results = ret.query(args.question, top_k=args.top_k)
            if args.context:
                doc = ret.store.conn.execute("SELECT filename FROM documents LIMIT 1").fetchone()
                title = doc["filename"] if doc else "Document"
                print(build_answer_context(results, title, args.question))
            else:
                print(json.dumps([asdict(r) for r in results], indent=2))

    elif args.cmd == "trace":
        with Retriever(args.db, mode="code") as ret:
            result = ret.trace_symbol(args.symbol, depth=args.depth)
            print(json.dumps(asdict(result), indent=2))

    elif args.cmd == "define":
        with Retriever(args.db, document_id=args.doc_id) as ret:
            defs = ret.lookup_definition(args.term)
            print(json.dumps(defs, indent=2))

    else:
        parser.print_help()
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())



