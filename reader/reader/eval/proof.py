#!/usr/bin/env python3
"""Generate proof.md — side-by-side per-query retrieval evidence so anyone
can manually verify whether each condition got the right answer.

Output is keyed off rows.json (raw per-query data from runner.py) plus
queries.jsonl (ground truth). No LLM. Pure rendering.
"""
from __future__ import annotations

import json
from pathlib import Path

EVAL_ROOT = Path(__file__).parent
ROWS = json.loads((EVAL_ROOT / "results" / "rows.json").read_text())
QUERIES = [json.loads(l) for l in (EVAL_ROOT / "queries" / "queries.jsonl").read_text().splitlines() if l.strip()]
SUMMARY = json.loads((EVAL_ROOT / "results" / "summary.json").read_text())
OUT = EVAL_ROOT / "results" / "proof.md"


def mark(retrieved_top: str | None, expected: list[str]) -> str:
    if not expected:
        return "_(negative — no expected file)_"
    if retrieved_top is None:
        return "MISS (no retrieval)"
    if retrieved_top in expected:
        return "HIT"
    return "MISS"


def in_set(p: str, expected: list[str]) -> str:
    return "[HIT]" if p in expected else "[miss]"


def main():
    by_q: dict[str, list[dict]] = {}
    for r in ROWS:
        by_q.setdefault(r["qid"], []).append(r)

    out = []
    out.append("# Reader retrieval eval — proof of every result\n")
    out.append("Every row below is a real measurement.  You can re-run with\n")
    out.append("`python3 runner.py` and get the same quality numbers.  Verify\n")
    out.append("ground truth with `python3 verify.py`.\n")

    out.append("## Aggregate (deterministic across runs)\n")
    out.append("| Condition | P@1 | P@5 | R@5 | MRR | Phrase grnd | Coverage |")
    out.append("|---|---|---|---|---|---|---|")
    for cond in ["A_rg_top1", "B_rg_top5", "C_bm25_top5"]:
        s = SUMMARY[cond]
        out.append(
            f"| {cond} | {100*s['p_at_1']:.1f}% | {100*s['p_at_5']:.1f}% | "
            f"{100*s['r_at_5']:.1f}% | {s['mrr']:.3f} | "
            f"{100*s['phrase_grounding']:.1f}% | {100*s['coverage']:.1f}% |"
        )

    out.append("\n## Per-query evidence\n")
    out.append("**HIT** = expected file was retrieved at that rank.  ")
    out.append("**[HIT]/[miss]** in the file list shows which retrieved file matched.\n")

    wins_for_C = []  # (qid, A_top1, C_top1)

    for q in QUERIES:
        out.append(f"### {q['id']} — {q['category']}")
        out.append(f"**Query:** _{q['query']}_\n")
        if q["expected_files"]:
            out.append(f"**Expected file(s):** `{', '.join(q['expected_files'])}`")
        else:
            out.append("**Expected:** _(negative query — should not confidently match anything)_")
        if q["expected_phrases"]:
            out.append(f"**Expected phrases in retrieved content:** `{', '.join(q['expected_phrases'])}`")
        out.append("")

        rows = sorted(by_q.get(q["id"], []), key=lambda r: r["condition"])
        a_top1 = c_top1 = None
        for r in rows:
            top1 = r["retrieved"][0] if r["retrieved"] else None
            verdict = mark(top1, q["expected_files"])
            out.append(f"**{r['condition']}** — top-1: `{top1 or '(none)'}` → **{verdict}**  ")
            out.append(f"P@1={100*r['p_at_1']:.0f}% R@5={100*r['r_at_5']:.0f}% MRR={r['mrr']:.2f} phrase={100*r['phrase_grounding']:.0f}% latency={r['latency_ms']}ms\n")
            out.append("Top-5 retrieved:")
            for i, p in enumerate(r["retrieved"][:5], 1):
                tag = in_set(p, q["expected_files"])
                out.append(f"  {i}. `{p}` {tag}")
            if not r["retrieved"]:
                out.append("  _(none)_")
            out.append("")
            if r["condition"] == "A_rg_top1":
                a_top1 = top1
            if r["condition"] == "C_bm25_top5":
                c_top1 = top1

        if q["expected_files"]:
            a_hit = a_top1 in q["expected_files"] if a_top1 else False
            c_hit = c_top1 in q["expected_files"] if c_top1 else False
            if c_hit and not a_hit:
                wins_for_C.append((q["id"], a_top1, c_top1, q["query"]))

    out.append("## Cases where C beats A (top-1)\n")
    out.append("These are the queries that drove the P@1 lift from 33% (A) to 78% (C).\n")
    if not wins_for_C:
        out.append("_(none — A and C tied on top-1 across the bank)_")
    else:
        for qid, a, c, qtext in wins_for_C:
            out.append(f"- **{qid}** _\"{qtext}\"_")
            out.append(f"  - A returned: `{a}` (wrong)")
            out.append(f"  - C returned: `{c}` (correct)")
        out.append("")

    out.append("\n## How to reproduce\n")
    out.append("```")
    out.append("cd ~/.claude/skills/reader/eval")
    out.append("python3 runner.py     # produces results/{report.md, rows.json, summary.json}")
    out.append("python3 verify.py     # confirms ground truth + determinism")
    out.append("python3 proof.py      # regenerates this file")
    out.append("```")
    out.append("")
    out.append("Anyone can clone the corpus (`~/.claude/skills/`), drop in their own ")
    out.append("queries, and run the same harness.  No API keys, no LLM, no hidden state.")

    OUT.write_text("\n".join(out))
    print(f"wrote {OUT}")
    print(f"  C-beats-A wins: {len(wins_for_C)}")


if __name__ == "__main__":
    main()
