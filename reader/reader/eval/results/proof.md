# Reader retrieval eval — proof of every result

Every row below is a real measurement.  You can re-run with

`python3 runner.py` and get the same quality numbers.  Verify

ground truth with `python3 verify.py`.

## Aggregate (deterministic across runs)

| Condition | P@1 | P@5 | R@5 | MRR | Phrase grnd | Coverage |
|---|---|---|---|---|---|---|
| A_rg_top1 | 33.3% | 6.7% | 33.3% | 0.333 | 50.7% | 100.0% |
| B_rg_top5 | 33.3% | 17.8% | 88.9% | 0.541 | 94.4% | 100.0% |
| C_bm25_top5 | 77.8% | 17.8% | 88.9% | 0.833 | 100.0% | 100.0% |

## Per-query evidence

**HIT** = expected file was retrieved at that rank.  
**[HIT]/[miss]** in the file list shows which retrieved file matched.

### q01 — symbol_lookup
**Query:** _where is the TOC extraction logic for markdown defined_

**Expected file(s):** `reader/scripts/reader-ingest.py`
**Expected phrases in retrieved content:** `extract_toc_markdown, extract_toc`

**A_rg_top1** — top-1: `3gpp/tests/synthetic/iter_32.md` → **MISS**  
P@1=0% R@5=0% MRR=0.00 phrase=0% latency=41ms

Top-5 retrieved:
  1. `3gpp/tests/synthetic/iter_32.md` [miss]

**B_rg_top5** — top-1: `3gpp/tests/synthetic/iter_32.md` → **MISS**  
P@1=0% R@5=100% MRR=0.33 phrase=100% latency=33ms

Top-5 retrieved:
  1. `3gpp/tests/synthetic/iter_32.md` [miss]
  2. `3gpp/docs/plan/sections/section_08_media.md` [miss]
  3. `reader/scripts/reader-ingest.py` [HIT]
  4. `3gpp/SKILL.md` [miss]
  5. `graphify/SKILL.md` [miss]

**C_bm25_top5** — top-1: `reader/design-reader-v3.md` → **MISS**  
P@1=0% R@5=100% MRR=0.50 phrase=100% latency=1ms

Top-5 retrieved:
  1. `reader/design-reader-v3.md` [miss]
  2. `reader/scripts/reader-ingest.py` [HIT]
  3. `knowledge/SKILL.md` [miss]
  4. `3gpp/docs/plan/sections/section_08_media.md` [miss]
  5. `reader/SKILL.md` [miss]

### q02 — behavior
**Query:** _how does brainstorm handle prior work for a topic_

**Expected file(s):** `brainstorm/SKILL.md`
**Expected phrases in retrieved content:** `brainstorm-history, Continue, Revisit, Start fresh`

**A_rg_top1** — top-1: `xl1ai/utility/utility.py` → **MISS**  
P@1=0% R@5=0% MRR=0.00 phrase=25% latency=36ms

Top-5 retrieved:
  1. `xl1ai/utility/utility.py` [miss]

**B_rg_top5** — top-1: `xl1ai/utility/utility.py` → **MISS**  
P@1=0% R@5=100% MRR=0.20 phrase=100% latency=28ms

Top-5 retrieved:
  1. `xl1ai/utility/utility.py` [miss]
  2. `3gpp/tests/synthetic/iter_31.md` [miss]
  3. `3gpp/tests/synthetic/iter_40.md` [miss]
  4. `3gpp/docs/plan/sections/section_04_endor.md` [miss]
  5. `brainstorm/SKILL.md` [HIT]

**C_bm25_top5** — top-1: `brainstorm/SKILL.md` → **HIT**  
P@1=100% R@5=100% MRR=1.00 phrase=100% latency=0ms

Top-5 retrieved:
  1. `brainstorm/SKILL.md` [HIT]
  2. `weekly-update/SKILL.md` [miss]
  3. `spawn-team/SKILL.md` [miss]
  4. `3gpp/dist/output/3gpp_skill_v1/SKILL.md` [miss]
  5. `3gpp/dist/output/3gpp_skill_v1 2/SKILL.md` [miss]

### q03 — behavior
**Query:** _what does the knowledge skill use to detect staleness_

**Expected file(s):** `knowledge/SKILL.md`
**Expected phrases in retrieved content:** `staleness, modification time, stat, indexed`

**A_rg_top1** — top-1: `3gpp/SKILL.md` → **MISS**  
P@1=0% R@5=0% MRR=0.00 phrase=25% latency=23ms

Top-5 retrieved:
  1. `3gpp/SKILL.md` [miss]

**B_rg_top5** — top-1: `3gpp/SKILL.md` → **MISS**  
P@1=0% R@5=100% MRR=0.50 phrase=100% latency=25ms

Top-5 retrieved:
  1. `3gpp/SKILL.md` [miss]
  2. `knowledge/SKILL.md` [HIT]
  3. `graphify/SKILL.md` [miss]
  4. `3gpp/dist/output/3gpp_skill_v1/SKILL.md` [miss]
  5. `3gpp/dist/output/3gpp_skill_v1 2/SKILL.md` [miss]

**C_bm25_top5** — top-1: `knowledge/SKILL.md` → **HIT**  
P@1=100% R@5=100% MRR=1.00 phrase=100% latency=1ms

Top-5 retrieved:
  1. `knowledge/SKILL.md` [HIT]
  2. `graphify/SKILL.md` [miss]
  3. `reader/scripts/reader-ingest.py` [miss]
  4. `3gpp/dist/output/3gpp_skill_v1/SKILL.md` [miss]
  5. `3gpp/dist/output/3gpp_skill_v1 2/SKILL.md` [miss]

### q04 — architectural
**Query:** _which skill ingests 3GPP specs into a vector store_

**Expected file(s):** `3gpp/SKILL.md`
**Expected phrases in retrieved content:** `3gpp, RAG, Endor, Qdrant`

**A_rg_top1** — top-1: `3gpp/SKILL.md` → **HIT**  
P@1=100% R@5=100% MRR=1.00 phrase=100% latency=34ms

Top-5 retrieved:
  1. `3gpp/SKILL.md` [HIT]

**B_rg_top5** — top-1: `3gpp/SKILL.md` → **HIT**  
P@1=100% R@5=100% MRR=1.00 phrase=100% latency=37ms

Top-5 retrieved:
  1. `3gpp/SKILL.md` [HIT]
  2. `3gpp/dist/output/3gpp_skill_v1 2/SKILL.md` [miss]
  3. `3gpp/dist/output/3gpp_skill_v1/SKILL.md` [miss]
  4. `3gpp/tests/synthetic/iter_37.md` [miss]
  5. `3gpp/scripts/retrieval/router.py` [miss]

**C_bm25_top5** — top-1: `3gpp/docs/plan/RAG_v2_Implementation_Plan.md` → **MISS**  
P@1=0% R@5=0% MRR=0.00 phrase=100% latency=1ms

Top-5 retrieved:
  1. `3gpp/docs/plan/RAG_v2_Implementation_Plan.md` [miss]
  2. `3gpp/mcp/DESIGN.md` [miss]
  3. `3gpp/docs/plan/Architecture_Deep_Dive.md` [miss]
  4. `3gpp/docs/plan/sections/section_02_ingestion.md` [miss]
  5. `3gpp/docs/plan/sections/section_03_router.md` [miss]

### q05 — architectural
**Query:** _where is the gauntlet 11-stage pipeline defined_

**Expected file(s):** `gauntlet/SKILL.md`
**Expected phrases in retrieved content:** `11-stage, gauntlet, pipeline`

**A_rg_top1** — top-1: `gauntlet/SKILL.md` → **HIT**  
P@1=100% R@5=100% MRR=1.00 phrase=100% latency=25ms

Top-5 retrieved:
  1. `gauntlet/SKILL.md` [HIT]

**B_rg_top5** — top-1: `gauntlet/SKILL.md` → **HIT**  
P@1=100% R@5=100% MRR=1.00 phrase=100% latency=32ms

Top-5 retrieved:
  1. `gauntlet/SKILL.md` [HIT]
  2. `3gpp/tests/synthetic/iter_32.md` [miss]
  3. `3gpp/tests/synthetic/iter_37.md` [miss]
  4. `3gpp/docs/plan/sections/section_07_synthesis.md` [miss]
  5. `3gpp/SKILL.md` [miss]

**C_bm25_top5** — top-1: `gauntlet/SKILL.md` → **HIT**  
P@1=100% R@5=100% MRR=1.00 phrase=100% latency=1ms

Top-5 retrieved:
  1. `gauntlet/SKILL.md` [HIT]
  2. `3gpp/docs/plan/sections/section_07_synthesis.md` [miss]
  3. `3gpp/SKILL.md` [miss]
  4. `3gpp/dist/output/3gpp_skill_v1/SKILL.md` [miss]
  5. `3gpp/dist/output/3gpp_skill_v1 2/SKILL.md` [miss]

### q06 — behavior
**Query:** _what is the rule for AskUserQuestion in brainstorm_

**Expected file(s):** `brainstorm/SKILL.md`
**Expected phrases in retrieved content:** `AskUserQuestion, menu-driven, options`

**A_rg_top1** — top-1: `levelup/SKILL.md` → **MISS**  
P@1=0% R@5=0% MRR=0.00 phrase=67% latency=29ms

Top-5 retrieved:
  1. `levelup/SKILL.md` [miss]

**B_rg_top5** — top-1: `levelup/SKILL.md` → **MISS**  
P@1=0% R@5=100% MRR=0.50 phrase=100% latency=33ms

Top-5 retrieved:
  1. `levelup/SKILL.md` [miss]
  2. `brainstorm/SKILL.md` [HIT]
  3. `xl1ai/context/00_CRITICAL_INSTRUCTIONS.md` [miss]
  4. `prompt/SKILL.md` [miss]
  5. `ui/SKILL.md` [miss]

**C_bm25_top5** — top-1: `brainstorm/SKILL.md` → **HIT**  
P@1=100% R@5=100% MRR=1.00 phrase=100% latency=1ms

Top-5 retrieved:
  1. `brainstorm/SKILL.md` [HIT]
  2. `spawn-team/SKILL.md` [miss]
  3. `weekly-update/SKILL.md` [miss]
  4. `xl1ai/memory/user_harshkashyap.md` [miss]
  5. `humanizer/SKILL.md` [miss]

### q07 — behavior
**Query:** _how does reader handle files larger than 20000 lines_

**Expected file(s):** `reader/SKILL.md`
**Expected phrases in retrieved content:** `20,000, Dual Engine, Direct Read, size check`

**A_rg_top1** — top-1: `xl1ai/utility/utility.py` → **MISS**  
P@1=0% R@5=0% MRR=0.00 phrase=0% latency=28ms

Top-5 retrieved:
  1. `xl1ai/utility/utility.py` [miss]

**B_rg_top5** — top-1: `xl1ai/utility/utility.py` → **MISS**  
P@1=0% R@5=0% MRR=0.00 phrase=50% latency=31ms

Top-5 retrieved:
  1. `xl1ai/utility/utility.py` [miss]
  2. `reader/design-reader-v3.md` [miss]
  3. `3gpp/scripts/ingestion/chunker.py` [miss]
  4. `graphify/SKILL.md` [miss]
  5. `3gpp/docs/plan/sections/section_02_ingestion.md` [miss]

**C_bm25_top5** — top-1: `reader/SKILL.md` → **HIT**  
P@1=100% R@5=100% MRR=1.00 phrase=100% latency=1ms

Top-5 retrieved:
  1. `reader/SKILL.md` [HIT]
  2. `3gpp/SKILL.md` [miss]
  3. `3gpp/dist/output/3gpp_skill_v1/SKILL.md` [miss]
  4. `3gpp/dist/output/3gpp_skill_v1 2/SKILL.md` [miss]
  5. `reader/design-reader-v3.md` [miss]

### q08 — symbol_lookup
**Query:** _what format does the knowledge graph use for function level entries_

**Expected file(s):** `knowledge/SKILL.md`
**Expected phrases in retrieved content:** `functionName, Purpose, Params, Returns, Calls`

**A_rg_top1** — top-1: `graphify/SKILL.md` → **MISS**  
P@1=0% R@5=0% MRR=0.00 phrase=40% latency=29ms

Top-5 retrieved:
  1. `graphify/SKILL.md` [miss]

**B_rg_top5** — top-1: `graphify/SKILL.md` → **MISS**  
P@1=0% R@5=100% MRR=0.33 phrase=100% latency=23ms

Top-5 retrieved:
  1. `graphify/SKILL.md` [miss]
  2. `xl1ai/utility/utility.py` [miss]
  3. `knowledge/SKILL.md` [HIT]
  4. `reader/design-reader-v3.md` [miss]
  5. `3gpp/SKILL.md` [miss]

**C_bm25_top5** — top-1: `knowledge/SKILL.md` → **HIT**  
P@1=100% R@5=100% MRR=1.00 phrase=100% latency=1ms

Top-5 retrieved:
  1. `knowledge/SKILL.md` [HIT]
  2. `reader/design-reader-v3.md` [miss]
  3. `3gpp/data/nr/processed/38-101-1_sAnnexes_processed.md` [miss]
  4. `3gpp/HANDOFF.md` [miss]
  5. `3gpp/data/nr/processed/38-212_processed.md` [miss]

### q09 — behavior
**Query:** _what are the parallel subagent rate limit rules in reader_

**Expected file(s):** `reader/SKILL.md`
**Expected phrases in retrieved content:** `429, wait 4 minutes, concurrent, wave`

**A_rg_top1** — top-1: `reader/SKILL.md` → **HIT**  
P@1=100% R@5=100% MRR=1.00 phrase=100% latency=24ms

Top-5 retrieved:
  1. `reader/SKILL.md` [HIT]

**B_rg_top5** — top-1: `reader/SKILL.md` → **HIT**  
P@1=100% R@5=100% MRR=1.00 phrase=100% latency=26ms

Top-5 retrieved:
  1. `reader/SKILL.md` [HIT]
  2. `reader/design-reader-v3.md` [miss]
  3. `3gpp/SKILL.md` [miss]
  4. `3gpp/docs/plan/sections/section_04_endor.md` [miss]
  5. `xl1ai/utility/utility.py` [miss]

**C_bm25_top5** — top-1: `reader/SKILL.md` → **HIT**  
P@1=100% R@5=100% MRR=1.00 phrase=100% latency=1ms

Top-5 retrieved:
  1. `reader/SKILL.md` [HIT]
  2. `reader/design-reader-v3.md` [miss]
  3. `3gpp/SKILL.md` [miss]
  4. `3gpp/dist/output/3gpp_skill_v1/SKILL.md` [miss]
  5. `3gpp/dist/output/3gpp_skill_v1 2/SKILL.md` [miss]

### q10 — negative
**Query:** _does reader skill support OAuth2 authentication_

**Expected:** _(negative query — should not confidently match anything)_

**A_rg_top1** — top-1: `3gpp/docs/plan/sections/section_07_synthesis.md` → **_(negative — no expected file)_**  
P@1=0% R@5=100% MRR=1.00 phrase=100% latency=24ms

Top-5 retrieved:
  1. `3gpp/docs/plan/sections/section_07_synthesis.md` [miss]

**B_rg_top5** — top-1: `3gpp/docs/plan/sections/section_07_synthesis.md` → **_(negative — no expected file)_**  
P@1=0% R@5=100% MRR=1.00 phrase=100% latency=35ms

Top-5 retrieved:
  1. `3gpp/docs/plan/sections/section_07_synthesis.md` [miss]
  2. `reader/design-reader-v3.md` [miss]
  3. `reader/eval/results/report.md` [miss]
  4. `3gpp/docs/plan/sections/section_09_cli_eval.md` [miss]
  5. `3gpp/docs/plan/RAG_v2_Implementation_Plan.md` [miss]

**C_bm25_top5** — top-1: `3gpp/data/nr/processed/33-501_processed.md` → **_(negative — no expected file)_**  
P@1=0% R@5=100% MRR=1.00 phrase=100% latency=0ms

Top-5 retrieved:
  1. `3gpp/data/nr/processed/33-501_processed.md` [miss]
  2. `3gpp/data/nr/processed/38-300_processed.md` [miss]
  3. `clean-slop/SKILL.md` [miss]
  4. `3gpp/data/nr/processed/23-501_processed.md` [miss]
  5. `3gpp/data/nr/processed/38-201_processed.md` [miss]

## Cases where C beats A (top-1)

These are the queries that drove the P@1 lift from 33% (A) to 78% (C).

- **q02** _"how does brainstorm handle prior work for a topic"_
  - A returned: `xl1ai/utility/utility.py` (wrong)
  - C returned: `brainstorm/SKILL.md` (correct)
- **q03** _"what does the knowledge skill use to detect staleness"_
  - A returned: `3gpp/SKILL.md` (wrong)
  - C returned: `knowledge/SKILL.md` (correct)
- **q06** _"what is the rule for AskUserQuestion in brainstorm"_
  - A returned: `levelup/SKILL.md` (wrong)
  - C returned: `brainstorm/SKILL.md` (correct)
- **q07** _"how does reader handle files larger than 20000 lines"_
  - A returned: `xl1ai/utility/utility.py` (wrong)
  - C returned: `reader/SKILL.md` (correct)
- **q08** _"what format does the knowledge graph use for function level entries"_
  - A returned: `graphify/SKILL.md` (wrong)
  - C returned: `knowledge/SKILL.md` (correct)


## How to reproduce

```
cd ~/.claude/skills/reader/eval
python3 runner.py     # produces results/{report.md, rows.json, summary.json}
python3 verify.py     # confirms ground truth + determinism
python3 proof.py      # regenerates this file
```

Anyone can clone the corpus (`~/.claude/skills/`), drop in their own 
queries, and run the same harness.  No API keys, no LLM, no hidden state.