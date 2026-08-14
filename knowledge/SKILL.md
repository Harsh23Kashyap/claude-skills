---
name: knowledge
version: 3.0.0
description: |
  Persistent codebase memory. Indexes a repository into a local SQLite store
  (chunks, embeddings, symbols, imports) and exposes hybrid retrieval so
  the assistant can resume understanding across sessions without rereading
  the whole repo. Replaces v2's plain-markdown knowledge graph with a
  queryable index. All implementation lives under this skill directory.
allowed-tools:
  - Read
  - Write
  - Edit
  - Grep
  - Glob
  - Bash
---

# Knowledge v3: Persistent Codebase Memory

Builds and queries a local index of a repository. Everything ships inside
this skill — no separate Python package, no `pip install -e`. Run commands
via `~/.claude/skills/knowledge/bin/mavis-knowledge ...` (or symlink it
into your PATH).

The index lives at `<workspace>/.claude/knowledge/` and includes:
  - `graph.md` — human-readable file-level summaries (v2 format, preserved)
  - `index.sqlite` — chunks + embeddings + symbols + imports
  - `repo_map.md` — 1-page architecture snapshot
  - `config.json` — model + chunk settings
  - `ignore.txt` — per-project ignore patterns
  - `eval/queries.jsonl` — retrieval eval set

## Auto-consult rule (read this first on session start)

If `.claude/knowledge/` does **not** exist in the current workspace,
the v3 index has never been bootstrapped. Run `mavis-knowledge register`
once before any consult; the directory does not appear on its own, and
`search` / `refresh` / `status` against an unindexed workspace fail with
empty results. (Register also writes the auto-load pointer into the
workspace's `AGENTS.md` / `HANDOFF.md` / `CLAUDE.md` so future sessions
consult the index automatically.)

When a session opens in a directory that has a `.claude/knowledge/`
folder, the agent should:

1. Read `.claude/knowledge/repo_map.md` for the 1-page architecture snapshot
2. For code questions, run `mavis-knowledge search "<query>"` to pull
   relevant chunks (top-K with file:line:snippet)
3. For "where is X defined" questions, run `mavis-knowledge symbol <name>`
4. For "what breaks if I change X", run `mavis-knowledge impact <file>`
5. For "I need to understand X", run `mavis-knowledge read-repo "<task>"`
   — returns a single markdown doc with map + pack + chunks + symbols
6. If results look stale OR this is the first run in a workspace (no `.claude/knowledge/index.sqlite`), run `mavis-knowledge index` for a full reindex; use `refresh` only when an index already exists and only changed files need syncing
7. To see index health, run `mavis-knowledge status`

This replaces v2's "check the graph file" rule. v3's index is queryable
and the agent should prefer it over re-reading the repo.

**Manifest rule (mandatory):** before reading `.claude/knowledge/repo_map.md`,
run `mavis-knowledge status` and surface a one-line manifest
(`files=N chunks=N size=…MB last_indexed=…`) if the index has > 10k chunks
or > 50MB. If the index has > 50k chunks, also note that a typical
search expansion can pull 5–10k chunks, so budget accordingly. Big
indexes are a feature, but the user should know what they're paying for.

Why mandatory, not advisory: when the rule was advisory, sessions with
large indexes skipped the manifest. The next session only learns the
index is large when a query slows down — too late to budget tokens.
Evidence: SigNoz OSS session 2026-07-16, index at 49,573 chunks (5x the
10k threshold) — manifest was not surfaced by the auto-consult rule
until an explicit `mavis-knowledge status` was run for other reasons.

**Cold-start latency:** the first `mavis-knowledge refresh` /
`mavis-knowledge index` on a freshly-registered workspace with ~1k files
takes 5-10 minutes (parsing + embedding). Await it with a long
`block_until_ms` (90-180s slices) or run it in the background; do **not**
treat the silent interval as a hang. Subsequent `refresh` is delta-only
and fast. Evidence: ragas workspace 2026-07-16, 1022 files /
33724 chunks, first refresh elapsed ~6 min before first stdout line.

## One-time setup

The skill bootstraps itself on first run. No separate install steps.

```sh
# Run from anywhere — the skill handles the rest.
mavis-knowledge doctor          # show what's installed
mavis-knowledge install         # explicit install / re-bootstrap

# Then in your repo:
cd /path/to/your/repo
mavis-knowledge register
```

What the skill does on first run (automatic, no user action needed):

1. Detects missing deps (rich, tree-sitter, sentence-transformers, torch, sqlite-vec, etc.)
2. `pip install`s them into the user's Python environment (one-time, ~2 min)
3. Creates a symlink at `~/.local/bin/mavis-knowledge` (if `~/.local/bin` exists)
4. Writes the auto-load pointer to your `AGENTS.md` (or `HANDOFF.md`)
5. If a v2 graph exists at `.claude/knowledge_graph.md` but `.claude/knowledge/graph.md` is missing, copies the v2 graph into the v3 location so the v2 layer stays visible to v3 commands.

After that, every chat session in a project that has `.claude/knowledge/`
auto-loads the pointer, and the agent knows to consult the index.

To skip the auto-install: `MAVIS_KNOWLEDGE_SKIP_INSTALL=1 mavis-knowledge ...`

## `knowledge --compact` — re-hydrate after a context compaction

When the context window is compacted, the agent silently loses part of its working memory (open files, recent decisions, live state). Run `knowledge --compact` to recover — either when the user says so, or automatically as the FIRST step the moment a session resumes from a compaction/summary.

This is RECOVERY, not a cold start — it resumes where work left off rather than re-onboarding from scratch:

1. Read **HANDOFF.md** first (and `AGENTS.md` if present) — the anchor for the current task, what's done, what's next, and which files were in play.
2. Re-read all the files that were active before the compaction — the touched code, the relevant LLD/HLD, and any drafts — in parallel (one reader agent per file/area) so it's fast, not serial.
3. Re-verify live state that may have moved during the gap: active MRs/PRs, build status, any running jobs — don't trust the pre-compaction snapshot.
4. Refresh the `mavis-knowledge` index if it looks stale (`mavis-knowledge status` first, then `refresh` if needed).

Difference from the full bootstrap on session start: `--compact` is anchored on HANDOFF.md and the files already in play (resume), whereas a cold-start bootstrap is a fresh first-load of a brand-new task (onboard). Use `--compact` after a compaction; use the cold-start flow when starting genuinely new work.

**When to run automatically:** the first user-visible action of any resumed session (after the `<system-reminder>` about compaction, if present) should be `knowledge --compact` before answering anything substantive. This is cheap (a few `Read` calls) and prevents the agent from acting on a stale view of the world.

## Index a project

```sh
mavis-knowledge index          # full reindex (~20s on a 1k-file repo)
mavis-knowledge refresh        # delta (only changed files)
```

## Commands

| command | purpose | phase |
|---|---|---|
| `doctor` | report dep + symlink status | bootstrap |
| `install` | install missing deps + ensure `~/.local/bin` symlink | bootstrap |
| `status` | show index health: file count, last sync, schema state | 0 |
| `ignore add/remove/list/reset` | manage per-project ignore patterns | 0 |
| `map` | generate the 1-page repo map | 1 |
| `register` | install auto-load pointer in AGENTS.md / HANDOFF.md | 1 |
| `index` | full reindex of the workspace | 2 |
| `refresh` | delta reindex (sha + mtime check) | 2 |
| `search <query>` | hybrid (semantic + BM25) search, top-K with file:line:snippet | 2 |
| `symbol <name>` | lookup function/class/type definition | 3 |
| `deps <file>` | show imports/importers of a file | 3 |
| `impact <file>` | show files transitively affected by a change | 3 |
| `pack <task>` | build a context pack (relevant files) for a task | 3 |
| `read-repo <task>` | high-level: load full repo context for a task | 3 |
| `eval` | run the retrieval eval set, report recall@5/@10 | 4 |

All commands accept `--workspace <path>` to operate on a non-cwd repo.

## What this skill does NOT do

- **No remote servers** — everything is local. The embedding model
  (`all-MiniLM-L6-v2`, 22M params) runs on CPU. The index is a single
  sqlite file.
- **No separate package** — the code lives at
  `~/.claude/skills/knowledge/scripts/mavis_knowledge/`. No `pip install
  -e`, no `pyproject.toml`. Run via `bin/mavis-knowledge` or
  `python -m mavis_knowledge` from inside the skill's `scripts/` dir.
- **No silent reindex** — reindex is explicit (`index` or `refresh`).
- **No call graph beyond imports** — function-level call graph is
  research-grade. The import graph covers 80% of "what depends on X"
  questions in practice.
- **No live file watcher** — `refresh` is delta-based on sha + mtime.

## What the skill DOES do for you (bootstrap)

| what | how | when |
|---|---|---|
| Install Python deps | `pip install` into your Python env | first run, if missing |
| Make `mavis-knowledge` work from any directory | symlink at `~/.local/bin/mavis-knowledge` | first run, if `~/.local/bin` exists |
| Pick the right Python | prefer `python3.11`, fall back to `python3` | every run |
| Skip the auto-install | `MAVIS_KNOWLEDGE_SKIP_INSTALL=1` env var | on demand |

## How a typical session goes

1. User opens a chat in their repo
2. Agent reads AGENTS.md / HANDOFF.md → sees the mavis-knowledge pointer
3. Agent reads `.claude/knowledge/repo_map.md` (1-page snapshot)
4. User asks a code question
5. Agent runs `mavis-knowledge search "..."` and uses the file:line:snippet
6. Agent may also run `symbol` / `impact` / `pack` as needed
7. Agent does the actual work using Read/Edit/Write tools

The assistant never has to reread the whole repo to know what's in it.

## Migration from v2

v2 stored a hand-maintained `.claude/knowledge_graph.md` at the repo root.
v3 replaces it with a live SQLite index under `.claude/knowledge/`. Once
`mavis-knowledge register` has run, the legacy `knowledge_graph.md` is
obsolete and should be deleted (it does not auto-sync). If both exist, the
v3 index under `.claude/knowledge/` is authoritative.

## Plan reference

Full design doc:
`~/.mavis/agents/mavis/workspace/plans/knowledge-v3-plan.md`
