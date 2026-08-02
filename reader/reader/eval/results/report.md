# Reader retrieval eval — results

- Corpus: `~/.claude/skills/` (386 files)
- Queries: 10 hand-labeled
- Conditions: A=ripgrep top-1, B=ripgrep top-5, C=BM25 top-5
- D (reader v3) reserved — not yet implemented

## Aggregate metrics (excluding negative queries)

| Condition | P@1 | P@5 | R@1 | R@5 | MRR | Phrase grnd | Latency p50 | Coverage |
|---|---|---|---|---|---|---|---|---|
| A_rg_top1 |  33.3% |   6.7% |  33.3% |  33.3% | 0.333 |  50.7% | 29 ms | 100.0% |
| B_rg_top5 |  33.3% |  17.8% |  33.3% |  88.9% | 0.541 |  94.4% | 32 ms | 100.0% |
| C_bm25_top5 |  77.8% |  17.8% |  77.8% |  88.9% | 0.833 | 100.0% | 1 ms | 100.0% |

## Per-query results

### q01 — _symbol_lookup_
> where is the TOC extraction logic for markdown defined

**Expected files:** `['reader/scripts/reader-ingest.py']`

| Condition | Retrieved (top 5) | P@1 | R@5 | MRR | Latency |
|---|---|---|---|---|---|
| A_rg_top1 | `3gpp/tests/synthetic/iter_32.md` |   0.0% |   0.0% | 0.00 | 41 ms |
| B_rg_top5 | `3gpp/tests/synthetic/iter_32.md`, `3gpp/docs/plan/sections/section_08_media.md`, `reader/scripts/reader-ingest.py`, `3gpp/SKILL.md`, `graphify/SKILL.md` |   0.0% | 100.0% | 0.33 | 33 ms |
| C_bm25_top5 | `reader/design-reader-v3.md`, `reader/scripts/reader-ingest.py`, `knowledge/SKILL.md`, `3gpp/docs/plan/sections/section_08_media.md`, `reader/SKILL.md` |   0.0% | 100.0% | 0.50 | 1 ms |

### q02 — _behavior_
> how does brainstorm handle prior work for a topic

**Expected files:** `['brainstorm/SKILL.md']`

| Condition | Retrieved (top 5) | P@1 | R@5 | MRR | Latency |
|---|---|---|---|---|---|
| A_rg_top1 | `xl1ai/utility/utility.py` |   0.0% |   0.0% | 0.00 | 36 ms |
| B_rg_top5 | `xl1ai/utility/utility.py`, `3gpp/tests/synthetic/iter_31.md`, `3gpp/tests/synthetic/iter_40.md`, `3gpp/docs/plan/sections/section_04_endor.md`, `brainstorm/SKILL.md` |   0.0% | 100.0% | 0.20 | 28 ms |
| C_bm25_top5 | `brainstorm/SKILL.md`, `weekly-update/SKILL.md`, `spawn-team/SKILL.md`, `3gpp/dist/output/3gpp_skill_v1/SKILL.md`, `3gpp/dist/output/3gpp_skill_v1 2/SKILL.md` | 100.0% | 100.0% | 1.00 | 0 ms |

### q03 — _behavior_
> what does the knowledge skill use to detect staleness

**Expected files:** `['knowledge/SKILL.md']`

| Condition | Retrieved (top 5) | P@1 | R@5 | MRR | Latency |
|---|---|---|---|---|---|
| A_rg_top1 | `3gpp/SKILL.md` |   0.0% |   0.0% | 0.00 | 23 ms |
| B_rg_top5 | `3gpp/SKILL.md`, `knowledge/SKILL.md`, `graphify/SKILL.md`, `3gpp/dist/output/3gpp_skill_v1/SKILL.md`, `3gpp/dist/output/3gpp_skill_v1 2/SKILL.md` |   0.0% | 100.0% | 0.50 | 25 ms |
| C_bm25_top5 | `knowledge/SKILL.md`, `graphify/SKILL.md`, `reader/scripts/reader-ingest.py`, `3gpp/dist/output/3gpp_skill_v1/SKILL.md`, `3gpp/dist/output/3gpp_skill_v1 2/SKILL.md` | 100.0% | 100.0% | 1.00 | 1 ms |

### q04 — _architectural_
> which skill ingests 3GPP specs into a vector store

**Expected files:** `['3gpp/SKILL.md']`

| Condition | Retrieved (top 5) | P@1 | R@5 | MRR | Latency |
|---|---|---|---|---|---|
| A_rg_top1 | `3gpp/SKILL.md` | 100.0% | 100.0% | 1.00 | 34 ms |
| B_rg_top5 | `3gpp/SKILL.md`, `3gpp/dist/output/3gpp_skill_v1 2/SKILL.md`, `3gpp/dist/output/3gpp_skill_v1/SKILL.md`, `3gpp/tests/synthetic/iter_37.md`, `3gpp/scripts/retrieval/router.py` | 100.0% | 100.0% | 1.00 | 37 ms |
| C_bm25_top5 | `3gpp/docs/plan/RAG_v2_Implementation_Plan.md`, `3gpp/mcp/DESIGN.md`, `3gpp/docs/plan/Architecture_Deep_Dive.md`, `3gpp/docs/plan/sections/section_02_ingestion.md`, `3gpp/docs/plan/sections/section_03_router.md` |   0.0% |   0.0% | 0.00 | 1 ms |

### q05 — _architectural_
> where is the gauntlet 11-stage pipeline defined

**Expected files:** `['gauntlet/SKILL.md']`

| Condition | Retrieved (top 5) | P@1 | R@5 | MRR | Latency |
|---|---|---|---|---|---|
| A_rg_top1 | `gauntlet/SKILL.md` | 100.0% | 100.0% | 1.00 | 25 ms |
| B_rg_top5 | `gauntlet/SKILL.md`, `3gpp/tests/synthetic/iter_32.md`, `3gpp/tests/synthetic/iter_37.md`, `3gpp/docs/plan/sections/section_07_synthesis.md`, `3gpp/SKILL.md` | 100.0% | 100.0% | 1.00 | 32 ms |
| C_bm25_top5 | `gauntlet/SKILL.md`, `3gpp/docs/plan/sections/section_07_synthesis.md`, `3gpp/SKILL.md`, `3gpp/dist/output/3gpp_skill_v1/SKILL.md`, `3gpp/dist/output/3gpp_skill_v1 2/SKILL.md` | 100.0% | 100.0% | 1.00 | 1 ms |

### q06 — _behavior_
> what is the rule for AskUserQuestion in brainstorm

**Expected files:** `['brainstorm/SKILL.md']`

| Condition | Retrieved (top 5) | P@1 | R@5 | MRR | Latency |
|---|---|---|---|---|---|
| A_rg_top1 | `levelup/SKILL.md` |   0.0% |   0.0% | 0.00 | 29 ms |
| B_rg_top5 | `levelup/SKILL.md`, `brainstorm/SKILL.md`, `xl1ai/context/00_CRITICAL_INSTRUCTIONS.md`, `prompt/SKILL.md`, `ui/SKILL.md` |   0.0% | 100.0% | 0.50 | 33 ms |
| C_bm25_top5 | `brainstorm/SKILL.md`, `spawn-team/SKILL.md`, `weekly-update/SKILL.md`, `xl1ai/memory/user_harshkashyap.md`, `humanizer/SKILL.md` | 100.0% | 100.0% | 1.00 | 1 ms |

### q07 — _behavior_
> how does reader handle files larger than 20000 lines

**Expected files:** `['reader/SKILL.md']`

| Condition | Retrieved (top 5) | P@1 | R@5 | MRR | Latency |
|---|---|---|---|---|---|
| A_rg_top1 | `xl1ai/utility/utility.py` |   0.0% |   0.0% | 0.00 | 28 ms |
| B_rg_top5 | `xl1ai/utility/utility.py`, `reader/design-reader-v3.md`, `3gpp/scripts/ingestion/chunker.py`, `graphify/SKILL.md`, `3gpp/docs/plan/sections/section_02_ingestion.md` |   0.0% |   0.0% | 0.00 | 31 ms |
| C_bm25_top5 | `reader/SKILL.md`, `3gpp/SKILL.md`, `3gpp/dist/output/3gpp_skill_v1/SKILL.md`, `3gpp/dist/output/3gpp_skill_v1 2/SKILL.md`, `reader/design-reader-v3.md` | 100.0% | 100.0% | 1.00 | 1 ms |

### q08 — _symbol_lookup_
> what format does the knowledge graph use for function level entries

**Expected files:** `['knowledge/SKILL.md']`

| Condition | Retrieved (top 5) | P@1 | R@5 | MRR | Latency |
|---|---|---|---|---|---|
| A_rg_top1 | `graphify/SKILL.md` |   0.0% |   0.0% | 0.00 | 29 ms |
| B_rg_top5 | `graphify/SKILL.md`, `xl1ai/utility/utility.py`, `knowledge/SKILL.md`, `reader/design-reader-v3.md`, `3gpp/SKILL.md` |   0.0% | 100.0% | 0.33 | 23 ms |
| C_bm25_top5 | `knowledge/SKILL.md`, `reader/design-reader-v3.md`, `3gpp/data/nr/processed/38-101-1_sAnnexes_processed.md`, `3gpp/HANDOFF.md`, `3gpp/data/nr/processed/38-212_processed.md` | 100.0% | 100.0% | 1.00 | 1 ms |

### q09 — _behavior_
> what are the parallel subagent rate limit rules in reader

**Expected files:** `['reader/SKILL.md']`

| Condition | Retrieved (top 5) | P@1 | R@5 | MRR | Latency |
|---|---|---|---|---|---|
| A_rg_top1 | `reader/SKILL.md` | 100.0% | 100.0% | 1.00 | 24 ms |
| B_rg_top5 | `reader/SKILL.md`, `reader/design-reader-v3.md`, `3gpp/SKILL.md`, `3gpp/docs/plan/sections/section_04_endor.md`, `xl1ai/utility/utility.py` | 100.0% | 100.0% | 1.00 | 26 ms |
| C_bm25_top5 | `reader/SKILL.md`, `reader/design-reader-v3.md`, `3gpp/SKILL.md`, `3gpp/dist/output/3gpp_skill_v1/SKILL.md`, `3gpp/dist/output/3gpp_skill_v1 2/SKILL.md` | 100.0% | 100.0% | 1.00 | 1 ms |

### q10 — _negative_
> does reader skill support OAuth2 authentication

**Expected files:** `(negative — none)`

| Condition | Retrieved (top 5) | P@1 | R@5 | MRR | Latency |
|---|---|---|---|---|---|
| A_rg_top1 | `3gpp/docs/plan/sections/section_07_synthesis.md` |   0.0% | 100.0% | 1.00 | 24 ms |
| B_rg_top5 | `3gpp/docs/plan/sections/section_07_synthesis.md`, `reader/design-reader-v3.md`, `reader/eval/results/report.md`, `3gpp/docs/plan/sections/section_09_cli_eval.md`, `3gpp/docs/plan/RAG_v2_Implementation_Plan.md` |   0.0% | 100.0% | 1.00 | 35 ms |
| C_bm25_top5 | `3gpp/data/nr/processed/33-501_processed.md`, `3gpp/data/nr/processed/38-300_processed.md`, `clean-slop/SKILL.md`, `3gpp/data/nr/processed/23-501_processed.md`, `3gpp/data/nr/processed/38-201_processed.md` |   0.0% | 100.0% | 1.00 | 0 ms |
