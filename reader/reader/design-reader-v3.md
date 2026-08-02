# Reader v3 — Design

Status: approved spec, pre-implementation
Date: 2026-05-22

Reader v3 turns the current ephemeral, single-file dual-engine reader into a
persistent, scaled, multi-file index for codebases and specs up to ~5M lines.
Folds in `/knowledge` features (importance ranking, dependency graph,
function-level entries, patterns detection, bootstrap, knowledge_graph.md
rendering, JSON export). `/3gpp` (spec RAG with Endor + multi-version diff)
stays separate.

---

## 1. Goals

- Handle 5M+ lines (codebase or spec) without re-ingesting between sessions.
- Persistent context across sessions — Q&A history, pinned snippets, session
  continuity.
- Hybrid retrieval: BM25 + dense vectors + reranker, with cross-reference
  expansion and symbol-aware lookups.
- Single-file storage per project under `.claude/reader-index/db.sqlite`.
- Backwards compatible with v2 ephemeral mode for one-off files.
- **Knowledge-graph capabilities** (folded from `/knowledge`):
  - Importance ranking (HIGH / MEDIUM / LOW) per file and per symbol.
  - Bidirectional dependency edges (imports_from / used_by) at file and
    symbol granularity.
  - Function-level entries for HIGH-importance files: purpose, params,
    returns, calls, called_by.
  - Pattern detection per file (OOP / functional / async / hooks / actors /
    reactive / procedural).
  - Auto-rendered `knowledge_graph.md` and `knowledge_graph.json`.
  - Auto-consult-graph-first behavior on code questions.

## 2. Non-goals

- Multi-version spec diff, spec-to-code mapping, equation extraction → `/3gpp`.
- Log analysis (DuckDB / ClickHouse style) → `/debugger`.
- Full LSP integration (def-use chains across compile units, type checking)
  — tree-sitter is enough; if you need LSP, run a real LSP.
- Test running, project scaffolding.

---

## 3. Architecture

```
/reader CLI ──► Ingest engine ──┐
                                 ├──► .claude/reader-index/db.sqlite
/reader CLI ──► Retrieval ──────┘    (FTS5 + sqlite-vec + tables)
```

One SQLite file per project. Embeddings via AFM (direct AFM call or via
Interlinked, whichever is wired).  Tree-sitter for symbol-aware code chunking.
ripgrep for regex/path-glob queries that bypass the index.

## 4. Storage schema

`.claude/reader-index/db.sqlite` (WAL mode):

```sql
files          (id, path, hash, mtime, size, file_type, language, line_count,
                toc_json, indexed_at,
                importance,         -- HIGH | MEDIUM | LOW
                patterns_json,      -- ['async', 'oop', ...]
                purpose,            -- 1-2 sentence file summary
                key_elements_json)  -- top-level exports/classes/functions
chunks         (id, file_id, line_start, line_end, chunk_type, symbol_name,
                parent_chunk_id, content, content_hash)
chunks_fts     -- virtual FTS5 on content + symbol_name (BM25)
chunks_vec     -- virtual vec0 with FLOAT[1024] embeddings
embedding_cache(content_hash PK, embedding BLOB, created_at)
symbols        (id, file_id, name, kind, line_start, line_end, chunk_id,
                purpose,            -- LLM-extracted, HIGH-importance only
                params_json,        -- function-level only
                returns)            -- function-level only
                -- kind: function | class | method | type | const
imports        (id, src_file_id, dst_file_id, dst_path_raw, kind, line)
                -- kind: import | include | require | from
                -- bidirectional via JOIN; dst_path_raw kept when unresolved
calls          (id, src_symbol_id, dst_symbol_name, dst_symbol_id, line)
                -- HIGH-importance files only; dst_symbol_id resolved when
                -- target lives in this index
refs           (id, src_chunk_id, ref_type, ref_target, resolved_chunk_id, line)
                -- ref_type: section | symbol | table | figure | file | spec
qa_history     (id, session_id, question, answer, cited_chunks, created_at)
pinned_chunks  (chunk_id PK, label, note, pinned_at)
sessions       (id PK, started_at, ended_at, last_query, last_files)
```

Notes:
- `embedding_cache` keyed by `content_hash` — identical content (e.g., a
  function copied between files, unchanged after edit) skips re-embedding.
  Primary cost saver at 5M-line scale.
- `chunk_type ∈ {section, function, class, paragraph, summary, page}`.
- `parent_chunk_id` builds a hierarchy: file-summary → dir-summary → repo-summary.
- `imports` and `calls` are populated per language by tree-sitter queries.
  Both store `dst_path_raw` / `dst_symbol_name` even when unresolved so we
  can answer "who imports lodash" without lodash being in the index.
- `files.importance` is computed at ingest from a heuristic
  (entry-point filename + symbol exports + inbound import count + path
  position). LLM-overridable via `/reader pin --importance HIGH path/to/file`.

## 5. Ingestion pipeline

### 5.1 Entry: `/reader index <path>`

`<path>` is a file or directory. Directory mode walks recursively.

### 5.2 Skip rules

- Honor `.gitignore` at every level
- Skip: `node_modules/`, `dist/`, `build/`, `target/`, `.git/`, `__pycache__/`
- Skip lockfiles: `*.lock`, `package-lock.json`, `Cargo.lock`, `Gemfile.lock`
- Skip generated: `*.pb.go`, `*_pb2.py`, `*.min.js`, `*.bundle.js`
- Skip binary (per `is_binary` heuristic from v2)

### 5.3 Per file

1. Compute SHA-256.
2. If hash matches `files.hash` → skip (incremental, no work).
3. Detect file type and language.
4. Chunk:
   - **Code** (tree-sitter): function / class / method boundary. Fallback:
     200-line window if grammar unavailable.
   - **Markdown / HTML / RST**: heading-bounded section. Target 600 tokens.
     Split if >1200 tokens at next subheading or paragraph.
   - **Plain text / PDF**: 600-token sliding window with 100-token overlap
     (~17%). Fallback: 200-line windows with 20-line overlap if no tokenizer.
   - **PDF**: page-bounded if no extracted headings.
5. Per chunk: compute `content_hash`. Look up in `embedding_cache`. Hit →
   reuse. Miss → batch (size 32) for AFM embedding.
6. Insert into `chunks`, `chunks_fts`, `chunks_vec`, `embedding_cache`.
7. Tree-sitter pass → `symbols` table (kind, line range, chunk link).
8. **Imports / includes / requires** via tree-sitter query → `imports` table
   (bidirectional after a resolution pass). Languages covered initially:
   py, c, cpp, swift, go, rust, js, ts, java.
9. Regex pass → `refs` table (prose-style cross-references for specs and md).
10. **Importance scoring** (heuristic, no LLM):
    - HIGH: entry points (`main.*`, `index.*`, `app.*`, `server.*`),
      route/API definition files, files with ≥5 inbound imports,
      files in shallow paths (`src/<top>/...`).
    - MEDIUM: utilities, middleware, helpers with ≥1 inbound import.
    - LOW: types, constants, configs, simple wrappers, files with
      0 inbound imports and trivial symbol count.
11. **Patterns detection** (regex on imports + tree-sitter on syntax):
    - `async` / `await` keywords → `async`
    - class definitions → `oop`
    - `useState` / `useEffect` / `function use*` → `hooks`
    - `actor` / `MainActor` → `actors`
    - higher-order fns + immutable patterns → `functional`
    - `Combine` / `Observable` / `Publisher` → `reactive`
12. **HIGH-importance file extras** — for each top-level symbol:
    - LLM extracts `purpose` (1 sentence), `params`, `returns`.
    - Tree-sitter extracts callees → `calls` table.
13. Per file: write `purpose`, `key_elements_json`, `importance`,
    `patterns_json` to `files` row.
14. After file done: emit one `chunk_type='summary'` row (LLM-generated, ~150
    tokens) with `parent_chunk_id = NULL` and a back-reference from each raw
    chunk to it.

### 5.4 After all files

- Emit one summary per directory rolling up file summaries (LLM, ~200 tokens).
- Emit one repo summary at root (~300 tokens).
- **Resolution pass**: walk `imports.dst_path_raw` and `calls.dst_symbol_name`
  to populate `dst_file_id` / `dst_symbol_id` foreign keys. Anything still
  unresolved stays as raw text (e.g., `lodash`, `numpy`).
- **Bootstrap shortcut**: when `/reader index` runs at the root of a repo
  that has never been indexed, after a size check (`AskUserQuestion`) it can
  prioritize entry points first (`main.*`, `index.*`, `app.*`, `server.*`,
  `routes.*`, `api.*`, `*config*`, `README.*`, `package.json`, `Cargo.toml`,
  `pyproject.toml`) and stream the rest as background work.

### 5.5 Streaming and resumability

- Files >500 MB: read in 4 MB windows, never full-load.
- Per-chunk commit (WAL mode).
- Resumable: on restart, query `files WHERE indexed_at IS NULL` and resume.
- Embedding batch flush every 1000 chunks.

## 6. Retrieval pipeline

### 6.1 Intent classifier

Heuristic router runs before any retrieval:

| Query pattern | Route |
|---|---|
| `where is \w+`, `definition of \w+`, `\w+ is defined where` | symbol lookup (skip RAG) |
| `callers of \w+`, `references to \w+`, `usages of \w+` | `calls` table reverse lookup (HIGH-importance files), then ripgrep fallback |
| `what does \w+ do`, `how does \w+ work`, `purpose of \w+` | knowledge-graph-first: read `symbols.purpose` and parent file's `purpose`; offer to drill into chunks |
| `imports of`, `who depends on`, `dependencies of` | `imports` table query (file → file edges) |
| `find`, `grep`, contains regex literals | ripgrep path |
| (anything else) | hybrid retrieval |

Ambiguous queries fall through to a single Sonnet call (~1K tokens) that picks
a route. Result is cached for the session.

### 6.2 Hybrid retrieval (default path)

`/reader query "<q>" [--scope file|dir|repo]`:

1. Embed query (cached by `content_hash` of the query text).
2. **Pass 1 — summary search.** Hybrid (BM25 + dense) over
   `chunks WHERE chunk_type='summary'` → top 5 summaries.
3. **Pass 2 — raw search.** Hybrid over raw chunks. Bias toward chunks under
   the top-5 summaries (parent_chunk_id chain). Combine with global top 30
   via reciprocal rank fusion. → top 30 candidates.
4. Boost: `pinned_chunks` ×1.5.
5. **Rerank top 30 → top 10** with cross-encoder if available, else Sonnet
   subagent rerank with line-cited reasoning.
6. **Cross-ref expansion** depth-1 on top 5: follow `refs.resolved_chunk_id`.
   Configurable to depth-2 via `--ref-depth`.
7. Build answer with `file:line_start-line_end` citations.
8. Persist Q&A to `qa_history` keyed by `session_id`.

### 6.3 Symbol lookup (`/reader symbol <name>`)

Direct: `SELECT * FROM symbols WHERE name = ?`. Returns file:line range and
the surrounding chunk content. No RAG.

### 6.4 Ripgrep path (`/reader grep <pattern> [--glob ...]`)

Wrapper around `rg` scoped to files in the index. Returns `file:line:
matched_text`. Each hit is linked to its `chunk_id` so results can feed back
into reranking if combined with semantic search.

## 7. Context retention

| Mechanism | Wired how |
|---|---|
| Q&A history | Every `/reader query` writes `qa_history` with `session_id`. Default: prior 5 Q&A rows injected as context on next call. `--no-history` disables. |
| Pinned chunks | `/reader pin <chunk_id> [--label]` after a query marks chunk canonical. Scored ×1.5 in retrieval. `/reader pinned` lists all. |
| Session continuity | On `/reader` invocation, check `sessions` for last 24h. If found: "Last session investigating X — continue?" |
| Cross-call memory | All `/reader` calls in one Claude session share `session_id`; history window threaded through automatically. |

## 8. CLI surface

```
/reader index <path>           build/refresh index
/reader bootstrap [<root>]     scope check + index (entry points first)
/reader learn <path>           alias for index, /knowledge muscle memory
/reader query "<q>"            hybrid search + answer
/reader read <path>            direct read using TOC + index
/reader symbol <name>          exact symbol lookup
/reader callers <name>         reverse call lookup (HIGH-importance files)
/reader imports <path>         deps for a file (imports + used_by)
/reader grep <pattern>         regex / glob path search
/reader explain <symbol>       NL walkthrough (uses query)
/reader show                   module-level synthesis (knowledge_graph.md style)
/reader codemap [--out <dir>]  generate ARCHITECTURE/CODEMAP/API_MAP/IMPORTANT_FILES
/reader graph [--md|--json]    render knowledge_graph.md or knowledge_graph.json
/reader status                 files, chunks, size, freshness
/reader refresh <path>         re-index stale entries
/reader watch <path>           re-index on change (fswatch/inotify)
/reader diff                   what changed since last index run
/reader history [--last N]     past Q&A
/reader pin <chunk_id>         canonical mark
/reader pin --importance HIGH <path>  override file importance
/reader pinned                 list pins
/reader resume                 continue last session
/reader clean                  remove stale entries (deleted files)
/reader export                 dump knowledge_graph.json
```

Old `/reader <file>` shape preserved — auto-detects: file under indexed dir →
use index; else fall back to v2 dual-engine flow (TOC + parallel subagents).

## 9. `/reader codemap` and `/reader graph` outputs

Generated idempotently from the index (no LLM round-trip beyond what's
already cached in summary chunks):

- **`CODEMAP.md`** — file tree, one-line `purpose` per file and per folder.
- **`API_MAP.md`** — public symbols grouped by file, kind ∈ {function, class,
  method, type, const}.
- **`ARCHITECTURE.md`** — top-level directory summaries + cross-ref graph
  rendered as a text edge list (`A.py:foo → B.py:bar`).
- **`IMPORTANT_FILES.md`** — files ranked by inbound refs, symbol density,
  pin count, and `files.importance`.

`/reader graph --md` renders a full **`knowledge_graph.md`** in the
`/knowledge` v2 format:

- TOC by module with file counts and stale flags
- Cross-module relationships table (from `imports`)
- Per-file entries: Language, Purpose, Key Elements, Dependencies (imports
  / used_by), Core Logic (LLM summary chunk), Patterns, Importance, Indexed
- Function-level entries for HIGH files: name, purpose, params, returns,
  calls, called_by

`/reader graph --json` writes **`knowledge_graph.json`** with the same
schema as `/knowledge` v2 export — drop-in replacement for tools that
already consume that format.

Default output dir: `./` (project root). Override with `--out`.

## 10. Auto-consult rule

When the user asks about code in a Claude session that has an indexed
project (`.claude/reader-index/db.sqlite` exists), reader v3 should be
consulted **before** reading source files:

1. Heuristic intent classifier (§6.1) routes the query.
2. For "what does X do" / "how does X work" / "where is X" patterns:
   - First read `symbols.purpose` and the parent `files.purpose`.
   - Cite the entry. Offer to read the actual file for more detail.
3. If the query has no graph hit: fall back to hybrid retrieval, then offer
   to add the missing file to the index.

This mirrors the `/knowledge` "Auto-Consult Rule" — graph first, files
second. Reader v3 honors it automatically when an index exists.

## 11. Migration from v2 and from /knowledge

- `.claude/reader-index/` absent → v2 ephemeral path runs (parallel subagents).
- v2's parallel-subagent fallback retained for files outside any index
  (one-off PDFs, log triage handed back).
- `scripts/reader-ingest.py` becomes `scripts/reader-cli.py` with subcommands:
  `index | query | symbol | grep | codemap | graph | status | bootstrap | …`.
  Old flags (`--toc-only`, `--ingest`, `--refs`) preserved for tooling
  compatibility.
- **`/knowledge` migration**: an existing `.claude/knowledge_graph.md`
  triggers a one-time importer. Each file entry seeds a `files` row
  (path, language, importance, purpose, key_elements, patterns), each
  function entry seeds a `symbols` row (with purpose, params, returns).
  Relationships table populates `imports`. After import, `/knowledge` calls
  can be aliased to reader v3 commands (`learn`→`index`, `show`→`show`,
  `refresh`→`refresh`, `bootstrap`→`bootstrap`, `export`→`graph --json`).

## 12. Cross-skill handoffs

When the intent classifier or content shape suggests a different skill,
return a one-line pointer rather than degrading:

- Log-shaped data → "This looks like log data; try `/debugger` instead."
- 3GPP / IEEE / RFC heavy spec work with multi-version diff or
  spec-to-code mapping → "Use `/3gpp` for protocol spec queries."
- Code questions on a non-indexed repo → offer `/reader bootstrap` first.

`/knowledge` is no longer a separate skill in v3 — its features are folded
in. The legacy skill stays installed for one release as a thin alias layer
that forwards to reader v3 commands.

## 13. Risks and mitigations

| Risk | Mitigation |
|---|---|
| AFM embedding cost on first 5M-line ingest (~25K chunks → ~780 batched calls) | Resumable + progress bar; once-per-project cost amortized via `embedding_cache` |
| `sqlite-vec` scale at 5M chunks (documented to ~5M) | Bench early. Fallback: FAISS sidecar file referenced from `chunks_vec` view |
| Tree-sitter grammar bundle (~10MB for py/c/cpp/swift/go/rust/js/ts/java) | Lazy-load grammars per language seen; cache compiled grammars in `~/.claude/skills/reader/grammars/` |
| No AFM rerank model | Sonnet subagent rerank fallback; 1 call per query, top-30→top-10 with line-cited reasoning |
| Index leaks code into git | Add `.claude/reader-index/` to skill setup script's `.gitignore` writer; `/reader status` warns if directory is tracked |
| Stale chunks from deleted files | `/reader clean` (manual) and `/reader index` (auto on next run) reconcile against filesystem |

## 14. Open questions

1. **Tokenizer choice.** AFM tokenizer vs `tiktoken` cl100k vs sentencepiece —
   pick one and standardize so chunk-size targets are consistent.
2. **Reranker.** Confirm AFM exposes (or doesn't) a cross-encoder rerank model.
   If not, Sonnet fallback is the path.
3. **Watch backend.** `fswatch` (mac) vs `inotify` (linux) vs Python
   `watchdog` — `watchdog` works cross-platform, may be slower at scale.
4. **Codemap regeneration.** Should `/reader index` auto-regenerate codemap
   after large diffs, or only on explicit `/reader codemap`? Default: explicit.

## 15. Implementation phases

Suggested ordering for the implementation session:

1. **Schema + ingest core** — files, chunks, FTS5, vec, embedding_cache,
   incremental hash check. Get a directory ingested end-to-end with
   placeholder embeddings.
2. **Real embeddings** — wire AFM (or Interlinked persistent path) into the
   batch pipeline. Validate cache hits.
3. **Tree-sitter symbol chunking** — code path. Add `symbols` table.
   Reference: function-boundary chunking only first; classes/methods next.
4. **Hybrid retrieval** — BM25 + dense + RRF. Single-pass first.
5. **Two-pass + reranker** — summary-first retrieval and Sonnet rerank
   fallback.
6. **Context retention** — `qa_history`, `pinned_chunks`, session continuity.
7. **Knowledge graph fold-in** — `imports` and `calls` tables per language,
   importance scoring heuristic, patterns detection, HIGH-importance
   function metadata extraction, `/reader graph --md` / `--json` renderers,
   `/reader show` / `callers` / `imports` / `bootstrap` commands,
   `knowledge_graph.md` legacy importer. Auto-consult rule wiring.
8. **Auxiliary commands** — `grep`, `codemap`, `status`, `watch`, `diff`,
   `clean`, `pin --importance`.
9. **Migration glue** — v2 fallback wiring, `/knowledge` alias layer,
   SKILL.md rewrite, tests.

Each phase ends with a small benchmark on a 50K-line corpus to catch scale
regressions before 5M-line bring-up.
