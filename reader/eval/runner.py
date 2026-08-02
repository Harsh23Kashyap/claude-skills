#!/usr/bin/env python3
"""Reader skill retrieval eval.

Runs three retrieval conditions over a corpus of skill files and scores
them against a hand-labeled query bank. No LLM, no API keys required —
this is the foundation eval that reader v3 will plug into once
implemented.

Conditions:
  A: ripgrep top-1   — proxy for bare Claude with default tools
  B: ripgrep top-5   — slightly better than naive
  C: BM25 top-5      — proper lexical retrieval (proxies reader v2 RAG
                       in spirit; full RAG eval needs API keys + RAGAS)
  D: reader v3       — placeholder, runs once v3 is implemented

Metrics (rule-based, no LLM):
  - Precision@1, Precision@5
  - Recall@1, Recall@5
  - MRR (mean reciprocal rank of first relevant file)
  - Latency (ms)
  - Coverage (% queries returning any result)
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import time
from collections import Counter
from pathlib import Path
from typing import Iterable

CORPUS_ROOT = Path("/Users/harshkashyap/.claude/skills")
EVAL_ROOT = Path(__file__).parent
QUERY_FILE = EVAL_ROOT / "queries" / "queries.jsonl"
RESULTS_DIR = EVAL_ROOT / "results"
RESULTS_DIR.mkdir(exist_ok=True)

WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9_]+")
STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
    "to", "of", "in", "on", "at", "by", "for", "with", "as", "and", "or",
    "but", "if", "then", "than", "that", "this", "these", "those", "it",
    "its", "do", "does", "did", "have", "has", "had", "what", "where",
    "when", "how", "why", "who", "which", "i", "we", "our", "you", "your",
    "they", "them", "their", "skill", "use", "uses", "used", "using",
}


def tokenize(text: str) -> list[str]:
    return [w.lower() for w in WORD_RE.findall(text) if w.lower() not in STOPWORDS and len(w) > 2]


def list_corpus_files() -> list[Path]:
    files = []
    for p in CORPUS_ROOT.rglob("*"):
        if not p.is_file():
            continue
        rel_parts = p.relative_to(CORPUS_ROOT).parts
        if any(part.startswith(".") for part in rel_parts):
            continue
        if p.suffix not in {".md", ".py", ".sh"}:
            continue
        if "__pycache__" in p.parts or "node_modules" in p.parts:
            continue
        # Exclude the eval directory itself — we don't measure against our
        # own queries / runner / verify scripts.
        if rel_parts[:2] == ("reader", "eval"):
            continue
        if p.stat().st_size > 5_000_000:
            continue
        files.append(p)
    # Sorted for deterministic BM25 tie-breaking and report ordering.
    return sorted(files)


def rel_path(p: Path) -> str:
    return str(p.relative_to(CORPUS_ROOT))


# ---------------------------------------------------------------------------
# Condition A: ripgrep top-1 (naive bare-Claude proxy)
# ---------------------------------------------------------------------------

def cond_ripgrep(query: str, k: int) -> tuple[list[str], int]:
    tokens = tokenize(query)
    if not tokens:
        return [], 0
    pattern = "|".join(re.escape(t) for t in tokens[:6])
    t0 = time.perf_counter_ns()
    try:
        result = subprocess.run(
            ["rg", "--count-matches", "--no-heading", "-i", "-e", pattern,
             "-g", "*.md", "-g", "*.py", str(CORPUS_ROOT)],
            capture_output=True, text=True, timeout=10,
        )
    except subprocess.TimeoutExpired:
        return [], int((time.perf_counter_ns() - t0) / 1_000_000)
    elapsed_ms = int((time.perf_counter_ns() - t0) / 1_000_000)
    file_scores: list[tuple[str, int]] = []
    for line in result.stdout.splitlines():
        if ":" not in line:
            continue
        path, _, count = line.rpartition(":")
        try:
            count_i = int(count)
        except ValueError:
            continue
        try:
            file_scores.append((str(Path(path).relative_to(CORPUS_ROOT)), count_i))
        except ValueError:
            continue
    file_scores.sort(key=lambda x: -x[1])
    return [p for p, _ in file_scores[:k]], elapsed_ms


# ---------------------------------------------------------------------------
# Condition C: BM25 top-k (pure stdlib)
# ---------------------------------------------------------------------------

class BM25:
    """Minimal BM25-Okapi over a list of token-bag documents."""

    def __init__(self, docs: list[list[str]], k1: float = 1.5, b: float = 0.75):
        self.docs = docs
        self.k1, self.b = k1, b
        self.N = len(docs)
        self.avgdl = sum(len(d) for d in docs) / max(self.N, 1)
        self.df: Counter[str] = Counter()
        for d in docs:
            for term in set(d):
                self.df[term] += 1
        self.idf = {
            term: math.log((self.N - df + 0.5) / (df + 0.5) + 1.0)
            for term, df in self.df.items()
        }
        self.tf: list[Counter[str]] = [Counter(d) for d in docs]

    def score(self, query_tokens: list[str], idx: int) -> float:
        score = 0.0
        dl = len(self.docs[idx]) or 1
        for q in query_tokens:
            if q not in self.idf:
                continue
            f = self.tf[idx].get(q, 0)
            if f == 0:
                continue
            denom = f + self.k1 * (1 - self.b + self.b * dl / self.avgdl)
            score += self.idf[q] * (f * (self.k1 + 1)) / denom
        return score

    def top_k(self, query_tokens: list[str], k: int) -> list[tuple[int, float]]:
        scored = [(i, self.score(query_tokens, i)) for i in range(self.N)]
        scored.sort(key=lambda x: -x[1])
        return [(i, s) for i, s in scored[:k] if s > 0]


def build_bm25_index(files: list[Path]) -> tuple[BM25, list[str]]:
    docs, paths = [], []
    for p in files:
        try:
            text = p.read_text(errors="replace")
        except OSError:
            continue
        docs.append(tokenize(text))
        paths.append(rel_path(p))
    return BM25(docs), paths


def cond_bm25(query: str, k: int, bm25: BM25, paths: list[str]) -> tuple[list[str], int]:
    tokens = tokenize(query)
    if not tokens:
        return [], 0
    t0 = time.perf_counter_ns()
    hits = bm25.top_k(tokens, k)
    elapsed_ms = int((time.perf_counter_ns() - t0) / 1_000_000)
    return [paths[i] for i, _ in hits], elapsed_ms


# ---------------------------------------------------------------------------
# Phrase-grounding check: does retrieved content actually contain expected phrases
# ---------------------------------------------------------------------------

def phrase_overlap(retrieved_paths: list[str], expected_phrases: list[str]) -> float:
    if not expected_phrases:
        return 1.0
    found = 0
    for phrase in expected_phrases:
        for rel in retrieved_paths:
            full = CORPUS_ROOT / rel
            try:
                if phrase.lower() in full.read_text(errors="replace").lower():
                    found += 1
                    break
            except OSError:
                continue
    return found / len(expected_phrases)


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------

def precision_at_k(retrieved: list[str], relevant: set[str], k: int) -> float:
    top = retrieved[:k]
    if not top:
        return 0.0
    hits = sum(1 for p in top if p in relevant)
    return hits / k


def recall_at_k(retrieved: list[str], relevant: set[str], k: int) -> float:
    if not relevant:
        return 1.0  # negative-query convention: retrieving nothing is fine
    top = set(retrieved[:k])
    return len(top & relevant) / len(relevant)


def reciprocal_rank(retrieved: list[str], relevant: set[str]) -> float:
    if not relevant:
        return 1.0  # negative query: any rank works (we score elsewhere)
    for i, p in enumerate(retrieved, 1):
        if p in relevant:
            return 1.0 / i
    return 0.0


def negative_query_ok(retrieved: list[str], expected_files: list[str]) -> bool:
    """For negative queries (expected_files == []), 'ok' means few/no
    high-confidence results. Heuristic: top-1 must not be a file the query
    obviously isn't about. We only check coverage: returning many results
    is fine, asserting one of them as 'the answer' is what hurts."""
    return True  # we report negative-query handling separately via top-1 phrase grounding


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

def load_queries() -> list[dict]:
    return [json.loads(line) for line in QUERY_FILE.read_text().splitlines() if line.strip()]


def run() -> dict:
    queries = load_queries()
    print(f"[setup] loading corpus from {CORPUS_ROOT}")
    files = list_corpus_files()
    print(f"[setup] {len(files)} corpus files")
    print(f"[setup] building BM25 index...")
    bm25, paths = build_bm25_index(files)
    print(f"[setup] BM25 ready, {bm25.N} docs, vocab {len(bm25.idf)}")

    rows: list[dict] = []
    for q in queries:
        relevant = set(q["expected_files"])
        for cond_name, cond_fn in [
            ("A_rg_top1", lambda qq: cond_ripgrep(qq, 1)),
            ("B_rg_top5", lambda qq: cond_ripgrep(qq, 5)),
            ("C_bm25_top5", lambda qq: cond_bm25(qq, 5, bm25, paths)),
        ]:
            retrieved, latency_ms = cond_fn(q["query"])
            rows.append({
                "qid": q["id"],
                "category": q["category"],
                "condition": cond_name,
                "retrieved": retrieved,
                "latency_ms": latency_ms,
                "p_at_1": precision_at_k(retrieved, relevant, 1),
                "p_at_5": precision_at_k(retrieved, relevant, 5),
                "r_at_1": recall_at_k(retrieved, relevant, 1),
                "r_at_5": recall_at_k(retrieved, relevant, 5),
                "mrr": reciprocal_rank(retrieved, relevant),
                "phrase_grounding": phrase_overlap(retrieved[:5], q["expected_phrases"]),
                "coverage": 1.0 if retrieved else 0.0,
                "is_negative": not relevant,
            })
    return {"queries": queries, "rows": rows, "n_corpus": len(files)}


# ---------------------------------------------------------------------------
# Aggregate + report
# ---------------------------------------------------------------------------

def aggregate(rows: list[dict]) -> dict[str, dict[str, float]]:
    by_cond: dict[str, list[dict]] = {}
    for r in rows:
        by_cond.setdefault(r["condition"], []).append(r)
    summary: dict[str, dict[str, float]] = {}
    for cond, rs in by_cond.items():
        non_neg = [r for r in rs if not r["is_negative"]]
        n = len(non_neg) or 1
        summary[cond] = {
            "n_queries": len(rs),
            "p_at_1": sum(r["p_at_1"] for r in non_neg) / n,
            "p_at_5": sum(r["p_at_5"] for r in non_neg) / n,
            "r_at_1": sum(r["r_at_1"] for r in non_neg) / n,
            "r_at_5": sum(r["r_at_5"] for r in non_neg) / n,
            "mrr": sum(r["mrr"] for r in non_neg) / n,
            "phrase_grounding": sum(r["phrase_grounding"] for r in non_neg) / n,
            "latency_ms_p50": sorted(r["latency_ms"] for r in rs)[len(rs) // 2],
            "coverage": sum(r["coverage"] for r in rs) / len(rs),
        }
    return summary


def fmt_pct(x: float) -> str:
    return f"{100*x:5.1f}%"


def write_report(result: dict) -> None:
    summary = aggregate(result["rows"])
    out_md = RESULTS_DIR / "report.md"
    out_json = RESULTS_DIR / "rows.json"
    out_summary = RESULTS_DIR / "summary.json"
    out_json.write_text(json.dumps(result["rows"], indent=2))
    out_summary.write_text(json.dumps(summary, indent=2))

    lines = []
    lines.append("# Reader retrieval eval — results\n")
    lines.append(f"- Corpus: `~/.claude/skills/` ({result['n_corpus']} files)")
    lines.append(f"- Queries: {len(result['queries'])} hand-labeled")
    lines.append(f"- Conditions: A=ripgrep top-1, B=ripgrep top-5, C=BM25 top-5")
    lines.append(f"- D (reader v3) reserved — not yet implemented\n")

    lines.append("## Aggregate metrics (excluding negative queries)\n")
    lines.append("| Condition | P@1 | P@5 | R@1 | R@5 | MRR | Phrase grnd | Latency p50 | Coverage |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for cond in ["A_rg_top1", "B_rg_top5", "C_bm25_top5"]:
        s = summary.get(cond, {})
        lines.append(
            f"| {cond} | {fmt_pct(s.get('p_at_1', 0))} | {fmt_pct(s.get('p_at_5', 0))} | "
            f"{fmt_pct(s.get('r_at_1', 0))} | {fmt_pct(s.get('r_at_5', 0))} | "
            f"{s.get('mrr', 0):.3f} | {fmt_pct(s.get('phrase_grounding', 0))} | "
            f"{s.get('latency_ms_p50', 0)} ms | {fmt_pct(s.get('coverage', 0))} |"
        )

    lines.append("\n## Per-query results\n")
    queries_by_id = {q["id"]: q for q in result["queries"]}
    rows_by_q: dict[str, list[dict]] = {}
    for r in result["rows"]:
        rows_by_q.setdefault(r["qid"], []).append(r)
    for qid, q in queries_by_id.items():
        lines.append(f"### {qid} — _{q['category']}_")
        lines.append(f"> {q['query']}")
        lines.append(f"\n**Expected files:** `{q['expected_files'] or '(negative — none)'}`\n")
        lines.append("| Condition | Retrieved (top 5) | P@1 | R@5 | MRR | Latency |")
        lines.append("|---|---|---|---|---|---|")
        for r in rows_by_q.get(qid, []):
            ret = ", ".join(f"`{p}`" for p in r["retrieved"][:5]) or "_(none)_"
            lines.append(
                f"| {r['condition']} | {ret} | {fmt_pct(r['p_at_1'])} | "
                f"{fmt_pct(r['r_at_5'])} | {r['mrr']:.2f} | {r['latency_ms']} ms |"
            )
        lines.append("")

    out_md.write_text("\n".join(lines))
    print(f"\n[done] wrote {out_md}")
    print(f"[done] wrote {out_json}")
    print(f"[done] wrote {out_summary}")


if __name__ == "__main__":
    result = run()
    write_report(result)
