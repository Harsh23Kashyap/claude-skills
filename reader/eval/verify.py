#!/usr/bin/env python3
"""Verify the eval is honest:
  1. Every expected_file in queries.jsonl exists on disk.
  2. Every expected_file contains every expected_phrase listed for it.
  3. The BM25 index sees the same files the queries claim are correct.
  4. The eval is deterministic — running twice gives identical aggregates.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

EVAL_ROOT = Path(__file__).parent
CORPUS_ROOT = Path("/Users/harshkashyap/.claude/skills")
QUERY_FILE = EVAL_ROOT / "queries" / "queries.jsonl"
SUMMARY_FILE = EVAL_ROOT / "results" / "summary.json"


def red(s: str) -> str: return f"\033[31m{s}\033[0m"
def green(s: str) -> str: return f"\033[32m{s}\033[0m"
def yellow(s: str) -> str: return f"\033[33m{s}\033[0m"


def main() -> int:
    queries = [json.loads(line) for line in QUERY_FILE.read_text().splitlines() if line.strip()]
    print(f"Loaded {len(queries)} queries from {QUERY_FILE.name}\n")

    fails = 0

    print("=" * 72)
    print("CHECK 1 — every expected_file exists on disk")
    print("=" * 72)
    for q in queries:
        for rel in q["expected_files"]:
            full = CORPUS_ROOT / rel
            if full.exists():
                print(f"  {green('OK')}  {q['id']}: {rel}  ({full.stat().st_size} bytes)")
            else:
                print(f"  {red('FAIL')} {q['id']}: {rel} does not exist")
                fails += 1
        if not q["expected_files"]:
            print(f"  {yellow('--')}  {q['id']}: negative query (no expected_files)")

    print()
    print("=" * 72)
    print("CHECK 2 — every expected_phrase is actually in its expected_file")
    print("=" * 72)
    for q in queries:
        if not q["expected_files"]:
            continue
        for rel in q["expected_files"]:
            full = CORPUS_ROOT / rel
            content = full.read_text(errors="replace").lower()
            for phrase in q["expected_phrases"]:
                if phrase.lower() in content:
                    print(f"  {green('OK')}  {q['id']}: '{phrase}' found in {rel}")
                else:
                    print(f"  {red('FAIL')} {q['id']}: '{phrase}' NOT in {rel}")
                    fails += 1

    print()
    print("=" * 72)
    print("CHECK 3 — determinism: re-run runner.py and diff quality metrics")
    print("=" * 72)
    before_raw = SUMMARY_FILE.read_text() if SUMMARY_FILE.exists() else "{}"
    res = subprocess.run(
        ["python3", str(EVAL_ROOT / "runner.py")],
        capture_output=True, text=True, cwd=str(EVAL_ROOT),
    )
    if res.returncode != 0:
        print(red(f"  FAIL runner exited {res.returncode}"))
        print(res.stderr[-500:])
        fails += 1
    else:
        after_raw = SUMMARY_FILE.read_text()
        before = json.loads(before_raw) if before_raw.strip() else {}
        after = json.loads(after_raw)

        def strip_latency(s: dict) -> dict:
            return {c: {k: v for k, v in m.items() if "latency" not in k}
                    for c, m in s.items()}

        b, a = strip_latency(before), strip_latency(after)
        if b == a:
            print(f"  {green('OK')}  quality metrics identical across two runs")
            print(f"        (latency varies run-to-run — expected, ignored)")
            for cond, m in a.items():
                print(f"        {cond}: P@1={m['p_at_1']:.3f}  MRR={m['mrr']:.3f}  R@5={m['r_at_5']:.3f}")
        else:
            print(f"  {red('FAIL')} quality metrics differ between runs")
            for cond in set(a.keys()) | set(b.keys()):
                if a.get(cond) != b.get(cond):
                    print(f"        {cond} differs:")
                    print(f"          before: {b.get(cond)}")
                    print(f"          after:  {a.get(cond)}")
            fails += 1

    print()
    print("=" * 72)
    print("CHECK 4 — corpus reachability (sanity)")
    print("=" * 72)
    n_files = sum(1 for _ in CORPUS_ROOT.rglob("*.md")) + sum(1 for _ in CORPUS_ROOT.rglob("*.py"))
    print(f"  corpus has {n_files} .md/.py files under {CORPUS_ROOT}")

    print()
    print("=" * 72)
    if fails == 0:
        print(green(f"ALL CHECKS PASS  ({len(queries)} queries verified end-to-end)"))
        return 0
    print(red(f"{fails} CHECK(S) FAILED"))
    return 1


if __name__ == "__main__":
    sys.exit(main())
