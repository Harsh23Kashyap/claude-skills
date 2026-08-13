---
name: reader
description: |
  Read and understand any source: local files (80+ formats), URLs, Confluence pages (SD/Corp),
  Radar tickets, ACP trace files (Bandicoot), crash dumps (.ips), and SWE code search.
  Handles any size. Trigger: /reader <file|url|rdar|query> [question]
allowed-tools:
  - Read
  - Bash
  - Grep
  - Glob
  - Agent
  - AskUserQuestion
  - mcp__apple-fetch__AppleFetch
  - mcp__apple-fetch__AppleSearch
  - mcp__confluence-sd__get_page
  - mcp__confluence-sd__search
  - mcp__confluence-sd__get_page_toc
  - mcp__confluence-corp__get_page
  - mcp__confluence-corp__search
  - mcp__confluence-corp__get_page_toc
  - mcp__radar-mcp-server__getProblemByIds
  - mcp__radar-mcp-server__findProblems
  - mcp__radar-mcp-server__getProblemKeyValues
  - mcp__bandicoot__bct_create_debug_session
  - mcp__bandicoot__bct_trace_import_files
  - mcp__bandicoot__bct_trace_search
  - mcp__bandicoot__bct_trace_query_language
  - mcp__bandicoot__bct_trace_get_message_parameters
  - mcp__bandicoot__bct_crash_load_crash_dump
  - mcp__bandicoot__bct_crash_run_analyzer
  - mcp__bandicoot__bct_crash_run_lldb_command
  - mcp__bandicoot__bct_crash_search_global_symbols
  - mcp__bandicoot__bct_devito_get_state
  - mcp__bandicoot__bct_devito_explore_json
  - mcp__swe-codesearch__search_code
  - mcp__swe-codesearch__get_code_context
---

# Reader: Large Document Understanding (v2)

Read anything regardless of size or source. Local files (80+ formats), URLs, Confluence, Radar, ACP traces, crash dumps, code search.

---

## Input Detection

| User says | Mode | Action |
|-----------|------|--------|
| `/reader large.md` | Summary | Ingest + parallel subagents, hierarchical summary |
| `/reader large.md "read all"` | Full Read | Parallel subagents read entire file section by section |
| `/reader large.md "What is X?"` | QA | Dual engine: RAG search + parallel subagent section scan |
| `/reader large.md "Section 5.2"` | Section | TOC extraction, find line range, read directly |
| `/reader small.md` | Direct | Just read (< 20,000 lines) |
| `/reader large.md --no-read` | RAG Only | Interlinked RAG search only, skip sequential reading |
| `/reader https://...` | URL | AppleFetch → markdown → normal pipeline |
| `/reader https://confluence.sd.apple.com/...` | Confluence SD | MCP get_page → markdown |
| `/reader https://confluence.corp.apple.com/...` | Confluence Corp | MCP get_page → markdown |
| `/reader rdar://NNNNNN` or `/reader rdar:NNNNNN` | Radar | MCP getProblemByIds → structured summary |
| `/reader path/to/file.acp "query"` | ACP Trace | Bandicoot bct_trace_* pipeline |
| `/reader path/to/crash.ips` | Crash Dump | Bandicoot bct_crash_* pipeline |
| `/reader --search "symbol or query"` | Code Search | SWE Codesearch |
| `/reader https://appleinc.webex.com/...` | Webex Recording | Download .mp4 first → convert + transcribe locally |
| `/reader meeting.mp4` or `.mov` | Video Transcription | ffmpeg + Whisper → full transcript |
| `/reader /path/to/dir/` | Directory Read | Walk recursively → convert each file → nested summary |
| `/reader /path/to/dir/ "question"` | Directory QA | Read all files, answer question across directory |
| `/reader --setup` | Setup | First-time install — venv, packages, MCP guidance |
| `/reader --help` | Help | Show all supported formats, sources, and flags |
| `/reader file.pdf --deep` | Deep PDF | Chunk → extract facts/evidence → SQLite → answer with citations |
| `/reader file.pdf --deep --persist` | Deep PDF (persistent) | Same but DB saved next to PDF for follow-up Q&A |
| `/reader file.pdf --deep "question"` | Deep PDF QA | Deep read + answer specific question |
| `/reader file.pdf --query "question" --persist` | Index Query | Re-use existing persistent index, no re-read |
| `/reader dir/ --index` | Codebase Index | Parse symbols, call graph, FTS5 index whole directory |
| `/reader dir/ --trace symbol` | Symbol Trace | Callers/callees up to depth 2, with file:line |
| `/reader dir/ --security` | Security Review | Static heuristic scan on indexed codebase |
| `/reader dir/ --status` | Index Status | Show DB stats: files, chunks, symbols, last-indexed |
| `/reader file.pdf --reset --deep` | Re-index | Wipe existing DB and re-ingest from scratch |

### Unsupported Sources

| Source | Status | Reason |
|--------|--------|--------|
| Box links (`box.apple.com/...`) | ❌ Not supported | Box MCP server not yet published by Box team |
| iCloud Drive links | ❌ Not supported | No MCP server available |
| SharePoint | ❌ Not supported | No MCP server available |
| Webex MCP (meeting API) | 🔜 Coming soon | Webex, Slack, and Mail MCP pending Apple approval |

> **Webex recordings today:** Download the `.mp4` recording file and run `/reader meeting.mp4` — ffmpeg + Whisper transcribes it locally. Sidecar `.vtt`/`.srt` transcripts (if you have them) are read directly as pass-through text.

---

## Step -2: Source Routing (Always First)

Before anything else, classify the input:

```
Flag --deep present                          → Mode 15: Deep PDF
Flag --index present                         → Mode 16: Codebase Index
Flag --trace present                         → Mode 17: Symbol Trace
Flag --query present (with --persist path)   → Mode 18: Index Query
Flag --security present                      → Mode 19: Security Review
Flag --status present                        → Mode 20: Index Status
Flag --reset present                         → wipe DB, then re-run Mode 15 or 16

Input starts with http:// or https://
  → contains "webex.com"                    → Prompt: "Download the recording file first, then run /reader meeting.mp4"
  → contains "confluence.sd.apple.com"      → Mode 7: Confluence SD
  → contains "confluence.corp.apple.com"    → Mode 8: Confluence Corp
  → contains "radar.apple.com"              → Mode 9: Radar
  → anything else                           → Mode 6: URL (AppleFetch)

Input starts with rdar:// or rdar:          → Mode 9: Radar
Input flag --search present                 → Mode 11: Code Search
Input is a local path
  → is a DIRECTORY (not a file)            → Mode 22: Directory Read
  → suffix .acp                            → Mode 10: ACP Trace (Bandicoot)
  → suffix .ips or .crash or .ips.gz      → Mode 10a: Crash Dump (Bandicoot)
  → anything else                         → Step -1: Pre-process (file converter)
```

---

## Step -1: Pre-process (Always First for local files)

Before checking file size, run the universal converter to handle non-text formats:

```bash
~/.claude/skills/reader/.venv/bin/python3 ~/.claude/skills/reader/scripts/reader-convert.py "<file_path>"
```

Parse the JSON output:
- If `was_converted` is `false`: use `original_path` for all subsequent steps
- If `was_converted` is `true`: use `converted_path` (a `.md` file in `/tmp/`) for all steps
- If `error` is non-null: report the error and stop

**For image files** (`.png`, `.jpg`, `.heic`, etc.): the converter produces metadata markdown.
Also pass the original image path directly to the `Read` tool for Claude's visual description.

**Supported conversion groups:**

| Group | Formats | Strategy |
|-------|---------|----------|
| A — Pass-through | `.txt .md .rst .csv .json .xml .yaml .toml .sql .html` + all code files | No conversion |
| B — PDF | `.pdf` | pymupdf page extraction → markdown |
| C — Images | `.png .jpg .jpeg .gif .tiff .bmp .webp .ico .heic .heif` | Pillow metadata + visual note |
| D — Office | `.docx .xlsx .pptx .doc .ppt .xls` | python-docx / openpyxl / python-pptx → markdown tables |
| E — Apple iWork | `.pages .key .numbers .rtf .rtfd` | osascript export → DOCX/PDF/XLSX → markdown |
| F — Archives | `.zip .tar .gz .tgz .bz2 .xz .7z .ipa .apk .jar` | Extract + recurse into inner files |
| G — Structured | `.sqlite .db .ipynb .plist .epub` | Schema + samples / cell-by-cell / plistlib |
| G+ — Xcode | `.xcodeproj .xcworkspace .mobileprovision .dSYM` | Bundle introspection |
| H — Media | `.mp4 .mov .mp3 .wav .m4a .aac .flac .ogg .avi .mkv .opus .wma` | Whisper `small` transcription + `mdls` metadata. Video: ffmpeg extracts audio track first. |

---

## Step 0: Size Check (Always First)

```bash
wc -l < "<file>" 2>/dev/null || echo "0"
stat -f%z "<file>" 2>/dev/null || stat -c%s "<file>" 2>/dev/null
```

| Lines | Strategy |
|-------|----------|
| < 20,000 | **Direct Read.** No RAG. Use the Read tool (chunked at 2000 lines if needed). |
| >= 20,000 | **Dual Engine.** Interlinked RAG + parallel subagent sequential reading. |

For PDF files, check byte size instead: < 500 KB = direct, >= 500 KB = dual engine.

---

## Mode 1: Direct Read (< 20,000 lines)

If the file is under 20,000 lines:
1. Read the file with the Read tool. For files over 2,000 lines, read in sequential 2,000-line chunks.
2. Answer whatever the user asked (summary, question, section).
3. Done. No RAG, no subagents needed.

---

## Mode 2: Question Answering (Dual Engine)

Trigger: file >= 20,000 lines AND a specific question (not a section reference).

### Workflow

1. **Extract TOC:**
```bash
python3 ~/.claude/skills/reader/scripts/reader-ingest.py "<file>" --toc-only
```
Parse the JSON output. Note the `toc` array and `line_count`.

2. **Ingest via Interlinked** (unless `--no-read` is the ONLY mode desired):
```bash
python3 ~/.claude/skills/reader/scripts/reader-ingest.py "<file>" --ingest
```
This calls `AI.learn()` with AJAXClient (AFM) embeddings into an ephemeral in-memory Qdrant store.

3. **RAG search:**
```python
# Called from within reader-ingest.py or inline:
from interlinked import Knowledge
results = Knowledge.search(query="<question>", limit=10, min_score=0.3, store_client=store)
```
In practice, run via bash:
```bash
python3 -c "
from interlinked import Knowledge
from interlinked.core.clients.qdrantclient import QdrantClient
# Note: store must be the same in-memory instance from ingest step
# For CLI usage, combine ingest+search in a single script invocation
"
```

**Important:** Since the store is in-memory and ephemeral, ingest and search MUST happen in the same Python process. For the SKILL.md workflow, the recommended pattern is:

- Use the Agent tool to spawn a subagent that runs a Python script combining ingest + search
- OR skip the RAG pass and rely on parallel subagents alone (still effective)

4. **Parallel subagent pass:**
Split the file by TOC (h1/h2 headings). Spawn parallel Agent subagents (model: sonnet), each reading its section:

**Subagent prompt:**
```
Read the file at {file_path} from line {offset} to line {offset+limit} using the Read tool.
Question: {question}

If this section contains information relevant to the question, extract
the relevant content with exact line numbers. If not, respond with
"NO_MATCH". Be thorough — include surrounding context, tables, and
cross-references.
```

- Target: ~2,000-3,000 lines per subagent
- Batch: 10-15 concurrent subagents per wave
- Wait for wave completion before launching next wave

5. **Merge results:**
Combine RAG chunks (if available) + subagent extractions. Deduplicate overlapping content. Synthesize final answer with line number citations.

6. **Cross-reference resolution:**
After merging results, check for unresolved cross-references in the answer content:
```bash
python3 ~/.claude/skills/reader/scripts/reader-ingest.py "<file>" --refs
```
For each reference (type=section) that appears in answer-relevant sections:
- Match the reference number against TOC entries
- If a match exists and it wasn't already read: spawn a follow-up subagent to read that section
- Include cross-referenced content under a "Referenced sections" appendix
- Depth limit: max 2 levels (A refs B, B refs C — stop at C)
- Max 3 additional follow-up reads per question

7. **Offer follow-up:** "Want me to read more context, or search for something else in this document?"

---

## Mode 3: Section Read

Trigger: file path AND a section reference (chapter name, section number, header text).

### Workflow

1. **Extract TOC:**
```bash
python3 ~/.claude/skills/reader/scripts/reader-ingest.py "<file>" --toc-only
```

2. **Find the matching section:**
Fuzzy match the user's section reference against TOC titles. If ambiguous, show matching candidates and ask user to pick.

3. **Calculate line range:**
- Start: the matched header's `line` number
- End: the next same-or-higher-level header's `line` number (or EOF)

4. **Read the section:**
- If section is < 20,000 lines: `Read` with offset and limit
- If section is >= 20,000 lines: fall back to dual engine within that section

5. **Present the content.** Offer: "Continue to the next section?"

---

## Mode 4: Full Read ("read the whole thing")

Trigger: user explicitly asks to read ALL content. Examples: "read the whole file", "read all", "don't skip anything".

### Workflow

1. **Extract TOC:**
```bash
python3 ~/.claude/skills/reader/scripts/reader-ingest.py "<file>" --toc-only
```

2. **Compute section ranges** from the TOC. Each section runs from its `line` to the next entry's `line` minus 1 (or EOF for last).

3. **Spawn parallel subagents** (model: sonnet), one per section:

**Subagent prompt:**
```
Read the file at {file_path} from line {offset} to line {offset+limit} using the Read tool.
This is section "{section_title}" of a {total_lines}-line {file_type} document.

Read the ENTIRE section content. Output it faithfully. Do not skip,
summarize, or truncate. If the section exceeds 2000 lines, read in
sequential 2000-line windows and output all content.
```

- Batch in waves of 10-15 concurrent subagents
- Each subagent outputs < 350 lines (split large sections across multiple subagents)

4. **For files with no useful TOC:**
Assign fixed 2,000-line chunks to subagents:
```
Subagent 1: lines 0-1999
Subagent 2: lines 2000-3999
Subagent 3: lines 4000-5999
...
```

5. **Merge results in order.** Present complete content. Nothing skipped.

---

## Mode 5: Summary (Default for Large Files)

Trigger: file path with no question, or explicit "summarize" / "what's in this file".

### Workflow

1. **Extract TOC:**
```bash
python3 ~/.claude/skills/reader/scripts/reader-ingest.py "<file>" --toc-only
```

2. **Present the TOC:**
```
This is a [line_count]-line [file_type] document ([file_size] MB). Structure:
[formatted TOC — h1 and h2 entries only for large docs]
```

3. **Read the introduction:**
Use `Read` with limit=200 on the original file to get the title/abstract/intro.

4. **Spawn parallel subagents** (model: sonnet) for section summaries:

**Subagent prompt:**
```
Read the file at {file_path} from line {offset} to line {offset+limit} using the Read tool.
This is section "{section_title}" of a {total_lines}-line {file_type} document.

Produce a 3-5 sentence summary covering: what this section is about,
key facts/decisions/definitions, and any references to other sections.
```

5. **Compile the hierarchical summary.**
Present section-by-section summaries under the TOC structure.

6. **Offer drill-down:** "Want me to go deeper on any section? Just name it."

---

## RAG-Only Mode (--no-read)

When `--no-read` is specified, skip the parallel subagent pass entirely. Use Interlinked RAG search only. Faster but may miss context that embeddings don't capture.

Workflow is the same as Mode 2 steps 1-3 (ingest + search), skip step 4 (subagents), go straight to step 5 (synthesize from RAG results only).

---

## Parallel Subagent Rules

- **Model:** Always use `model: sonnet` for subagents (fast, reliable for reading)
- **Lines per subagent:** ~2,000-3,000 (split at TOC boundaries when available)
- **Batch size:** 10-15 concurrent subagents per wave
- **Output limit:** < 350 lines per subagent
- **Rate limit handling:** If 429, wait 4 minutes before retrying the wave
- **Large sections:** If a TOC section exceeds 3,000 lines, split it into multiple subagents at 2,000-line boundaries
- **No TOC fallback:** Fixed 2,000-line chunks
- **Repo-wide reads (>100 files):** Do not split the directory across parallel subagents. Each subagent reads one full file but consumes per-subagent context that gets truncated; in one observed session, 5 parallel subagents launched over a 234-file Python repo stalled mid-Read and never produced final outputs, leaving the transcript without usable summaries. For repo-wide reads, read representative files directly in the main session and merge into the knowledge graph or handoff yourself.

---

## Error Handling

| Problem | Fallback |
|---------|----------|
| `interlinked` not installed | Print: `pip install interlinked`. Fall back to subagent-only mode (no RAG search, sequential reading still works). |
| `AI.learn()` fails (network/auth) | Warn user. Fall back to subagent-only mode. |
| `Knowledge.search()` returns empty | Use subagent results exclusively. |
| Binary file detected (not PDF) | For `.dat` and similar binary files with embedded text (e.g., TReSS `command.dat`): run `strings <file>` via Bash and read the output — do NOT refuse. For truly unreadable binaries (no text content), refuse with "This is a binary file." |
| PDF with no text | Warn: "This PDF appears to be image-based. Text extraction returned no content." |
| Subagent rate limited (429) | Wait 4 minutes, retry wave. |
| TOC extraction finds no headers | Fall back to fixed 2,000-line chunks for subagent assignment. |
| MCP tool unavailable | Report which MCP server is not connected; suggest `/reader <local-copy>` fallback. |
| Confluence page not found | Try `mcp__confluence-sd__search` or `mcp__confluence-corp__search` with title keywords. |
| Radar ticket not found | Try `mcp__radar-mcp-server__findProblems` with title/component keywords. |
| Bandicoot session fails | Retry `bct_create_debug_session`; if persists, report session error verbatim. |

---

## Mode 6: URL / Web Page (AppleFetch)

Trigger: input starts with `http://` or `https://` and is NOT Confluence or Radar.

1. Fetch the URL:
```
mcp__apple-fetch__AppleFetch(url="<url>")
```

2. The result is HTML or markdown. Write it to a temp file: `/tmp/reader-url-<hash>.md`

3. Feed the temp file into the normal pipeline at Step 0 (size check → modes 1-5).

4. If AppleFetch fails (auth required, not-found, timeout): try `mcp__apple-fetch__AppleSearch` with the URL domain + title as query, then offer the top result.

---

## Mode 7: Confluence SD Page

Trigger: URL contains `confluence.sd.apple.com`, OR user says "read confluence page X", OR passes a numeric page ID.

**Extract page ID:**
- From URL: `https://confluence.sd.apple.com/pages/viewpage.action?pageId=NNNNNN` → `NNNNNN`
- From URL: `https://confluence.sd.apple.com/display/SPACE/Page+Title` → use search first
- If no URL, just a title: use search to find it

**Get the page:**
```
mcp__confluence-sd__get_page(page_id="NNNNNN", convert_to_markdown=true)
```

**If only a title / space is known (no ID):**
```
mcp__confluence-sd__search(query="<title or keywords>", space_key="<SPACE if known>", limit=5)
```
Pick the best match from results, confirm with user if ambiguous, then `get_page`.

**Get TOC for large pages:**
```
mcp__confluence-sd__get_page_toc(page_id="NNNNNN")
```

**Present:**
- Page title, space, last-modified, author
- TOC (if available)
- Full content (feed into normal pipeline for large pages — treat the returned markdown as the file)

---

## Mode 8: Confluence Corp Page

Identical to Mode 7 but using `mcp__confluence-corp__*` tools.

Trigger: URL contains `confluence.corp.apple.com`.

```
mcp__confluence-corp__get_page(page_id="NNNNNN", convert_to_markdown=true)
mcp__confluence-corp__search(query="<keywords>", limit=5)
mcp__confluence-corp__get_page_toc(page_id="NNNNNN")
```

Same presentation and pipeline as Mode 7.

---

## Mode 9: Radar Ticket

Trigger: input is `rdar://NNNNNN`, `rdar:NNNNNN`, `FB NNNNNN`, `radar.apple.com/problem/NNNNNN`, or just a bare 8-digit number that looks like a Radar ID.

**Fetch by ID:**
```
mcp__radar-mcp-server__getProblemByIds(ids=["NNNNNN"])
```

**If not found by ID, search:**
```
mcp__radar-mcp-server__findProblems(query="<title or component keywords>", limit=5)
```

**Fetch extended metadata:**
```
mcp__radar-mcp-server__getProblemKeyValues(problem_id="NNNNNN")
```

**Present as structured summary:**
```
# Radar NNNNNN: <title>

**State:** <state>  **Priority:** <priority>  **Component:** <component>
**Assignee:** <assignee>  **Created:** <date>  **Modified:** <date>

## Description
<description>

## Resolution / Notes
<resolution or latest comment>

## Key/Value Metadata
<table of all key-value pairs from getProblemKeyValues>
```

Then offer: "Want me to search for related Radars or linked Confluence pages?"

---

## Mode 10: ACP Trace File (Bandicoot)

Trigger: file extension is `.acp`.

ACP files are binary cellular trace captures. Use Bandicoot MCP — do NOT run through the Python converter.

**Step 1 — Create a debug session:**
```
mcp__bandicoot__bct_create_debug_session()
```
Save the returned `session_id`.

**Step 2 — Import the ACP file:**
```
mcp__bandicoot__bct_trace_import_files(session_id="<id>", file_paths=["<abs_path_to_.acp>"])
```

**Step 3 — Check query language syntax (first time):**
```
mcp__bandicoot__bct_trace_query_language(session_id="<id>")
```

**Step 4 — Search for relevant messages:**

If the user provided a question/query, search for it:
```
mcp__bandicoot__bct_trace_search(session_id="<id>", query="<user_question>", limit=50)
```

If no question (summary mode), run a broad survey:
```
mcp__bandicoot__bct_trace_search(session_id="<id>", query="error | fail | timeout | disconnect", limit=100)
```
Then a second pass:
```
mcp__bandicoot__bct_trace_search(session_id="<id>", query="RRC | NAS | MAC | PHY | PDCP | RLC", limit=50)
```

**Step 5 — Drill into interesting messages:**
For each high-value hit, fetch its parameters:
```
mcp__bandicoot__bct_trace_get_message_parameters(session_id="<id>", message_id="<msg_id>")
```

**Step 6 — Present findings:**
- Timeline of key events (by SFN/timestamp)
- Errors and anomalies
- Protocol state transitions
- Cross-reference with user question if provided

Offer: "Want me to search for a specific SFN range, message type, or UE ID?"

---

## Mode 10a: Crash Dump / IPS File (Bandicoot)

Trigger: file extension is `.ips`, `.crash`, or `.ips.gz`.

**Step 1 — Create a debug session:**
```
mcp__bandicoot__bct_create_debug_session()
```

**Step 2 — Load the crash dump:**
```
mcp__bandicoot__bct_crash_load_crash_dump(session_id="<id>", crash_file_path="<abs_path>")
```

**Step 3 — Run the crash analyzer:**
```
mcp__bandicoot__bct_crash_run_analyzer(session_id="<id>")
```

**Step 4 — Symbolicate key frames:**
For each unsymbolicated frame in the backtrace, search for the symbol:
```
mcp__bandicoot__bct_crash_search_global_symbols(session_id="<id>", symbol_name="<mangled_name>")
```

**Step 5 — Run LLDB commands if needed:**
```
mcp__bandicoot__bct_crash_run_lldb_command(session_id="<id>", command="bt")
mcp__bandicoot__bct_crash_run_lldb_command(session_id="<id>", command="frame info")
```

**Step 6 — Explore decoded state via Devito (if analyzer produces JSON):**
```
mcp__bandicoot__bct_devito_get_state(session_id="<id>")
mcp__bandicoot__bct_devito_explore_json(session_id="<id>", path="<json_path>")
```

**Present:**
```
# Crash: <process_name> — <exception_type>

**Crashed Thread:** <N>  **OS:** <version>  **Device:** <model>
**Build:** <app_version>  **Date:** <timestamp>

## Crash Reason
<exception_type>: <exception_message>
Address: <crash_address>

## Backtrace (Thread N — crashed)
<symbolicated frames with file:line where available>

## Root Cause
<analyzer summary>

## Key Frames
<top 5 frames with source if available>
```

Offer: "Want me to search for the crashing symbol in the codebase using SWE codesearch?"

---

## Mode 11: SWE Code Search

Trigger: `--search` flag, OR user asks "search for X in code", OR after a crash analysis to find source context.

**Basic search:**
```
mcp__swe-codesearch__search_code(query="<symbol, function, or concept>", limit=20)
```

**Get context around a result:**
```
mcp__swe-codesearch__get_code_context(file_path="<path>", line_number=<N>, context_lines=30)
```

**Present:**
- Top results grouped by file
- For each result: file path, line number, surrounding context (10 lines)
- If called after crash analysis: correlate with crashed frame

Offer: "Want me to read the full file at `<path>`?" → feed into normal reader pipeline.

---

## Mode 12: Setup (`--setup`)

Trigger: user runs `/reader --setup` or says "set up the reader skill" / "first time setup".

**Run the setup script:**
```bash
python3 ~/.claude/skills/reader/scripts/reader-setup.py --setup
```

**What it does:**
1. Finds Python 3.13 (skips 3.14 — broken `ensurepip` on macOS; falls back to 3.12/3.11)
2. Creates `~/.claude/skills/reader/.venv` with `--system-site-packages`
   - **Why `--system-site-packages`?** Apple's pip proxy (`pypi.apple.com`) fails SSL cert verification on a clean venv (no Apple CA bundle). Inheriting system site-packages gives pre-installed `docx`/`Pillow` and lets remaining packages install with `--trusted-host`
3. Installs: `pymupdf python-docx openpyxl python-pptx Pillow py7zr fpdf2 PyYAML tomlkit`
   - Uses `--trusted-host pypi.apple.com` to bypass Apple's self-signed cert issue
4. Checks system tools: `pandoc`, `sips`, `textutil`, `mdls`, `osascript`, `security`
5. Shows MCP setup guidance

**MCP setup (after the script):**
```bash
# Interactive wizard (recommended):
claude mcp-setup
# Select: apple-fetch, radar, swe-codesearch, confluence

# Or install individually:
claude mcp add apple-fetch
claude mcp add radar
claude mcp add swe-codesearch
claude mcp add confluence

# Verify:
claude mcp list
```

**Bandicoot:** Provided by the spark plugin — install from the plugin marketplace, not via `claude mcp add`.

**Confluence Corp personal token:** Go to `confluence.corp.apple.com` → Profile → Personal Access Tokens → Generate. Set in `~/.claude.json` under the confluence-corp server config.

**Force reinstall:**
```bash
python3 ~/.claude/skills/reader/scripts/reader-setup.py --setup --force
```

---

## Mode 13: Health Check (`--health`)

Trigger: user runs `/reader --health` or says "check reader skill health" / "is reader set up correctly".

**Step 1 — Run Python/system health check:**
```bash
python3 ~/.claude/skills/reader/scripts/reader-setup.py --health --pretty
```

**Step 2 — Check each MCP server** by probing a lightweight tool call:

| MCP | Probe call |
|-----|-----------|
| apple-fetch | `mcp__apple-fetch__AppleFetch(url="https://apple.com")` — just check it responds |
| confluence-sd | `mcp__confluence-sd__search(query="test", limit=1)` |
| confluence-corp | `mcp__confluence-corp__search(query="test", limit=1)` |
| radar | `mcp__radar-mcp-server__getCurrentUserDSID()` |
| bandicoot | `mcp__bandicoot__bct_hi_bandicoot()` |
| swe-codesearch | `mcp__swe-codesearch__search_code(query="main", limit=1)` |

**Step 3 — Present the combined health table:**

```
# Reader Skill — Health Report

## Python Environment
| Component        | Status  | Version   | Notes                     |
|------------------|---------|-----------|---------------------------|
| .venv            | ✅ OK   | Python 3.13.x | ~/.claude/skills/reader/.venv |
| pymupdf          | ✅ OK   | 1.27.2    | PDF conversion            |
| python-docx      | ✅ OK   | 1.2.0     | .docx conversion          |
| openpyxl         | ✅ OK   | 3.1.5     | .xlsx conversion          |
| python-pptx      | ✅ OK   | 1.0.2     | .pptx conversion          |
| Pillow           | ✅ OK   | 11.3.0    | Image metadata            |
| py7zr            | ✅ OK   | 1.1.0     | .7z extraction            |
| PyYAML / tomlkit | ✅ OK   | 6.0.2     | Structured data           |

## System Tools
| Tool      | Status  | Path                      | Impact if Missing         |
|-----------|---------|---------------------------|---------------------------|
| pandoc    | ✅ OK   | /opt/homebrew/bin/pandoc  | PDF fallback conversion   |
| sips      | ✅ OK   | /usr/bin/sips             | HEIC → JPEG conversion    |
| textutil  | ✅ OK   | /usr/bin/textutil         | .doc/.ppt/.rtf conversion |
| mdls      | ✅ OK   | /usr/bin/mdls             | Media metadata extraction |
| osascript | ✅ OK   | /usr/bin/osascript        | iWork export              |
| security  | ✅ OK   | /usr/bin/security         | .mobileprovision decode   |

## MCP Servers
| Server           | Status       | Modes Enabled              | Impact if Missing                        |
|------------------|--------------|----------------------------|------------------------------------------|
| apple-fetch      | ✅ Connected | Mode 6 (URL fetching)      | Cannot read URLs / Apple internal pages  |
| confluence-sd    | ✅ Connected | Mode 7 (Confluence SD)     | Cannot read confluence.sd.apple.com      |
| confluence-corp  | ✅ Connected | Mode 8 (Confluence Corp)   | Cannot read confluence.corp.apple.com    |
| radar            | ✅ Connected | Mode 9 (Radar tickets)     | Cannot read or search Radar tickets      |
| bandicoot        | ✅ Connected | Mode 10/10a (ACP + crash)  | Cannot decode traces or crash dumps      |
| swe-codesearch   | ✅ Connected | Mode 11 (code search)      | Cannot search Apple codebases            |

## Unsupported Sources
| Source       | Reason                                          |
|--------------|-------------------------------------------------|
| Box links    | Box MCP server not yet available from Box team  |
| iCloud Drive | No MCP server available                         |
```

Replace ✅/❌ for each row based on actual probe results.

For any ❌ MCP: show the exact install command from the setup guide above.

---

## Mode 14: Help (`--help`)

Trigger: user runs `/reader --help` or "what can reader do" / "reader commands".

Present this complete reference:

---

### /reader — Complete Command Reference

**Local Files**

| Command | Description |
|---------|-------------|
| `/reader file.md` | Summarize any file (auto-detects size) |
| `/reader file.md "read all"` | Read every word, nothing skipped |
| `/reader file.md "What is X?"` | Answer a question about the file |
| `/reader file.md "Section 5"` | Jump to a specific section |
| `/reader file.md --no-read` | RAG-only search (faster, less thorough) |

**Supported File Formats (80+ types)**

| Group | Extensions |
|-------|-----------|
| Text / Markdown | `.txt .md .rst .org .log` |
| Code | `.py .js .ts .swift .go .rs .cpp .java .kt .rb .sh` + 30 more |
| Office (Word/Excel/PowerPoint) | `.docx .xlsx .pptx .doc .xls .ppt` |
| Apple iWork | `.pages .numbers .key .rtf .rtfd` |
| PDF | `.pdf` |
| Images | `.png .jpg .jpeg .gif .tiff .bmp .webp .ico .heic .heif` |
| Archives | `.zip .tar .gz .tgz .bz2 .xz .7z .ipa .apk .jar .whl` |
| Structured Data | `.sqlite .db .ipynb .plist .epub .json .yaml .toml .csv .xml` |
| Xcode / Apple Dev | `.xcodeproj .xcworkspace .mobileprovision .dSYM .storyboard .xib` |
| Media (metadata) | `.mp4 .mov .mp3 .wav .m4a .aac .flac .ogg` |

**Remote Sources & MCP**

| Command | Description | Requires |
|---------|-------------|---------|
| `/reader https://some-url.com` | Fetch any URL | apple-fetch MCP |
| `/reader https://confluence.sd.apple.com/pages/...` | Read Confluence SD page | confluence-sd MCP |
| `/reader https://confluence.corp.apple.com/pages/...` | Read Confluence Corp page | confluence-corp MCP |
| `/reader rdar://12345678` | Read a Radar ticket | radar MCP |
| `/reader path/to/trace.acp "query"` | Decode ACP cellular trace | bandicoot MCP |
| `/reader path/to/crash.ips` | Symbolicate crash dump | bandicoot MCP |
| `/reader --search "NSURLSession"` | Search Apple codebases | swe-codesearch MCP |
| `/reader meeting.mp4` | Transcribe Webex/any recording | local (ffmpeg + Whisper) |

**Coming soon (pending Apple approval):** Webex meeting API, Slack, Mail MCP integrations.

**Unsupported Sources**

| Source | Status |
|--------|--------|
| `box.apple.com/...` links | ❌ Not supported — Box MCP not yet available from Box team |
| iCloud Drive links | ❌ Not supported |

**Utility Commands**

| Command | Description |
|---------|-------------|
| `/reader --health` | Check all dependencies and MCP connectivity |
| `/reader --setup` | First-time install (venv + packages + MCP guidance) |
| `/reader --help` | Show this help |

---



**Reader skill venv** (`~/.claude/skills/reader/.venv`) — isolated, never touches your project venv:
- `pymupdf` — PDF text extraction
- `python-docx` — .docx conversion
- `openpyxl` — .xlsx/.numbers conversion
- `python-pptx` — .pptx conversion
- `Pillow` — image metadata
- `py7zr` — .7z archive extraction
- `fpdf2` — synthetic PDF generation (test only)
- `tomlkit`, `PyYAML` — structured data

**macOS system tools used** (no install needed): `sips`, `textutil`, `mdls`, `osascript`, `security`

**Reader RAG (optional):** `pip install interlinked` for semantic search on large files

---

## What This Skill Does NOT Do

- Modify the original file
- Use external embedding models or make external model API calls (all embeddings go through Interlinked/AFM)
- Handle image-only PDFs (no OCR)
- Handle truly binary/proprietary formats with no extraction path (e.g. `.dmg`, encrypted archives without password)
- Persist vector state across sessions (ephemeral in-memory store)

---

## Mode 15: Deep PDF (`--deep`)

Trigger: `/reader file.pdf --deep` or `/reader file.pdf --deep "question"`.

**Context isolation:** Each PDF gets its own SQLite DB identified by file hash. No facts from PDF A ever appear in answers about PDF B.

**DB path:**
- One-time: `/tmp/reader-deep-<sha256[:8]>.sqlite` (auto-cleaned on next `--reset`)
- Persistent: `<pdf_dir>/.reader-index/<stem>-<sha256[:8]>.sqlite` (requires `--persist`)

### Workflow

1. **Run converter** (Step -1) to get text version:
```bash
~/.claude/skills/reader/.venv/bin/python3 ~/.claude/skills/reader/scripts/reader-convert.py "<file.pdf>"
```

2. **Chunk the PDF:**
```bash
~/.claude/skills/reader/.venv/bin/python3 ~/.claude/skills/reader/scripts/reader-deep.py chunk \
  --pdf "<file.pdf>" --db "<db_path>"
```
Outputs: `{document_id, chunk_count, strategy, chunk_ids}`. Strategy auto-detects: TOC → heading-window → page-window → token-overlap.

3. **For each chunk, extract structured facts** — build prompt then parse response:
```bash
~/.claude/skills/reader/.venv/bin/python3 ~/.claude/skills/reader/scripts/reader-deep.py prompt \
  --db "<db_path>" --chunk-id <N>
```
Send the printed prompt to Claude (inline), parse the JSON response, store it:
```bash
~/.claude/skills/reader/.venv/bin/python3 ~/.claude/skills/reader/scripts/reader-deep.py store \
  --db "<db_path>" --chunk-id <N> --json '<extraction_json>'
```
Process chunks in batches of 5 (to stay within rate limits). Each extraction produces facts, definitions, constraints, and evidence quotes with page citations.

4. **Retrieve and synthesize answer:**
```bash
~/.claude/skills/reader/.venv/bin/python3 ~/.claude/skills/reader/scripts/reader-retrieval.py query \
  "<question>" --db "<db_path>" --doc-id <document_id> --context
```
The `--context` flag outputs the anti-poisoning answer block — pass it to Claude for final synthesis.

**Anti-poisoning preamble (always included):**
`"Answer ONLY from the evidence below. Document: '{title}'. Do not use information from other documents or outside knowledge."`

5. **For persistent mode (`--persist`), store Q&A history:**
The retrieval script automatically includes prior Q&A from the same `session_id` + `document_id` pair. Cross-session history is NOT loaded.

6. **Output format:**
```
# Deep Read: {filename}
**Chunks processed:** N | **Facts extracted:** M | **DB:** {path}

## Answer
{synthesized answer with [Source N, page P] citations}

## Key facts extracted
- [HIGH] {fact} — page {P}
- [HIGH] {constraint} — page {P}
...

## Want to go deeper?
Run `/reader {file} --query "follow-up question" --persist` to query without re-reading.
```

---

## Mode 16: Codebase Index (`--index`)

Trigger: `/reader dir/ --index` or `/reader file.py --index`.

**DB path:** `<project_root>/.reader-index/codebase-<dir_hash[:8]>.sqlite`

### Workflow

1. **Index the directory:**
```bash
~/.claude/skills/reader/.venv/bin/python3 ~/.claude/skills/reader/scripts/reader-index.py index \
  "<dir_or_file>" --db "<db_path>" [--incremental]
```
- Uses tree-sitter for Python, C, C++, Swift, Go, Rust, JS, TS, Java, Kotlin, Ruby
- Regex fallback for Perl, SQL, XML, and generic files
- Skips: `.git`, `node_modules`, `__pycache__`, `.venv`, `vendor`, `build`, `dist`
- `--incremental`: skips files where SHA-256 hash unchanged

2. **Run resolution pass** (links callee names → symbol IDs):
```bash
~/.claude/skills/reader/.venv/bin/python3 ~/.claude/skills/reader/scripts/reader-index.py resolve \
  --db "<db_path>"
```

3. **Present index summary:** files indexed, symbol count, call edges resolved, languages found.

4. **Offer:** "Ready for queries. Try `/reader dir/ --trace <symbol>` or `/reader dir/ --query 'how does X work?'`"

---

## Mode 17: Symbol Trace (`--trace`)

Trigger: `/reader dir/ --trace symbol_name`.

```bash
~/.claude/skills/reader/.venv/bin/python3 ~/.claude/skills/reader/scripts/reader-retrieval.py trace \
  "<symbol_name>" --db "<db_path>"
```

**Present as call chain:**
```
# Trace: symbol_name

**Definition:** file.py:L42–L89 (function)

## Callers (symbols that call symbol_name)
- cmd_chunk → reader-deep.py:L301

## Callees (symbols that symbol_name calls)
- extract_pdf_text → reader-deep.py:L35
- _chunk_by_toc → reader-deep.py:L67
- _chunk_by_headings → reader-deep.py:L105

## Call chains (depth 2)
cmd_chunk → symbol_name → extract_pdf_text
cmd_chunk → symbol_name → _chunk_by_toc
```

---

## Mode 18: Index Query (`--query`)

Trigger: `/reader file.pdf --query "question" --persist` (DB must already exist from `--deep --persist`).

Skips re-chunking and re-extraction. Uses existing DB.

```bash
~/.claude/skills/reader/.venv/bin/python3 ~/.claude/skills/reader/scripts/reader-retrieval.py query \
  "<question>" --db "<db_path>" --doc-id <N> --context
```

If DB doesn't exist: prompt user to run `--deep --persist` first.
If file hash changed: warn "PDF may have changed since last index. Run `--reset --deep --persist` to re-ingest."

---

## Mode 19: Security Review (`--security`)

Trigger: `/reader dir/ --security`.

Requires an existing codebase index (run `--index` first).

Runs three targeted queries against the indexed DB:

1. SQL injection risks:
```bash
.../reader-retrieval.py query "dynamic SQL string concatenation format sprintf" --db <db> --mode code
```

2. Memory safety (C/C++):
```bash
.../reader-retrieval.py query "malloc free strcpy gets pointer dereference" --db <db> --mode code
```

3. Authentication/authorization gaps:
```bash
.../reader-retrieval.py query "authentication authorization permission check bypass" --db <db> --mode code
```

Present findings as a security review table with file:line citations, severity heuristics (based on symbol name + content), and confidence notes. Always flag uncertainty: "This is a heuristic scan, not a formal static analysis."

---

## Mode 20: Index Status (`--status`)

Trigger: `/reader dir/ --status` or `/reader file.pdf --status`.

Finds the appropriate DB based on path hash, then:

```bash
~/.claude/skills/reader/.venv/bin/python3 ~/.claude/skills/reader/scripts/reader-index.py status \
  --db "<db_path>"
```

**Present:**
```
# Reader Index Status

**DB:** .reader-index/codebase-abc123.sqlite
**Documents:** 47 files
**Chunks:** 1,203
**Symbols:** 892 (Python: 541, C++: 351)
**Call edges:** 4,218 (resolved: 3,891 / 93%)
**Memories:** 0 (code mode — no LLM extraction)
**Last indexed:** 2026-06-05 14:22:18

Use `--index --incremental` to update changed files.
Use `--query "question"` to search the index.
```

---

## Mode 21: Webex Recordings (local file)

> **Note:** Webex, Slack, and Mail MCP integrations are pending Apple approval and not yet available. This mode covers what works today: reading downloaded recording files.

Trigger: user pastes a Webex URL or asks to read a Webex meeting.

### What works today

If the user provides a **Webex recording URL**, respond:
> "The Webex MCP is not yet approved for use. To read this recording, download the `.mp4` file from the Webex player and then run:
> ```
> /reader /path/to/recording.mp4
> ```
> This transcribes the audio using local speech recognition. If the recording has a transcript, download the `.vtt` file instead — it's faster and more accurate."

### Sidecar transcript (fastest path)

Webex recording pages often have a "Download transcript" button that produces a `.vtt` file. Pass-through: `.vtt` and `.srt` files are plain text — reader reads them directly without any conversion:

```
/reader meeting-transcript.vtt
/reader meeting-transcript.srt
```

### Local .mp4 transcription (fallback)

```
/reader recording.mp4
```

ffmpeg extracts the audio track, Whisper `small` transcribes it locally. Works for any video file — Webex, Zoom, Teams, QuickTime.

### Coming soon

- **Webex MCP** — direct API access: meeting metadata, speaker labels, participants, live meetings
- **Slack MCP** — read channels, threads, files
- **Mail MCP** — read email threads

These are pending Apple internal approval. When approved, they will be added as new modes with no change to the existing command syntax.

---

## Mode 22: Directory Read (recursive)

Trigger: input is a local directory path (with or without trailing `/`).

Reads ALL files in the directory recursively. Groups by subdirectory. Converts each file through the Step -1 pipeline. Presents a nested hierarchical summary.

### Workflow

**Step 1 — Inventory:**
```bash
~/.claude/skills/reader/.venv/bin/python3 ~/.claude/skills/reader/scripts/reader-dir.py \
  inventory "<dir>" --max-files 200
```

Parse the JSON output:
- `total_files`: how many readable files found
- `total_tokens_est`: estimated total tokens
- `truncated`: true if > 200 files (show warning)
- `directories`: top-level subdirectory names
- `files`: array of `{path, abs_path, category, ext, size_bytes, tokens_est}`
- `by_dir`: files grouped by subdirectory

**Step 2 — Size check + confirmation:**

| Files found | Action |
|-------------|--------|
| ≤ 20 files | Auto-read all, no confirmation needed |
| 21–100 files | Read all, warn "This will read N files (~T tokens estimated)" |
| > 100 files | Show tree, ask: "Read all N files, or pick specific subdirectories?" — additionally, if >50% of the listed files are non-code (PNGs, `.log`, browser data dirs like `playwright_profile/`), surface that count: "N of the M files are non-code (PNGs, logs, browser data). Read code-only (~K files) instead?" |
| `truncated: true` | Show warning: "200-file limit hit — use `--max-files N` to increase" |

**Step 3 — Show directory tree first:**
```bash
~/.claude/skills/reader/.venv/bin/python3 ~/.claude/skills/reader/scripts/reader-dir.py \
  tree "<dir>" --depth 4
```

Present the tree so the user can see the structure before reading begins.

**Step 4 — Read files (grouped by directory):**

Process subdirectories one at a time. For each file in the group:

1. Run converter:
```bash
~/.claude/skills/reader/.venv/bin/python3 ~/.claude/skills/reader/scripts/reader-convert.py "<abs_path>"
```

2. Read the converted file using the normal pipeline (Mode 1 for small files, Mode 5 summary for large).

3. Keep a running `{path: summary}` map.

**Batching rules:**
- Process 5–10 files concurrently (parallel subagents, model: sonnet)
- Each subagent: read one file, return a 2-4 sentence summary + key facts
- Wait for batch before starting next batch

**Step 5 — Compile hierarchical output:**

```
# Directory: /path/to/dir/   (N files, ~T tokens)

## Structure
<directory tree>

## Contents

### subdir-a/   (N files)
- **file1.md** — <2-sentence summary>
- **file2.py** — <key functions: foo(), bar()>
- **data.csv** — <rows, columns, content type>

### subdir-b/   (N files)
- **config.yaml** — <key config values>
- **README.md** — <what this subdir is>

### (root files)
- **main.py** — <entry point, key responsibilities>
...

## Cross-directory themes
<if a question was asked: synthesized answer citing file:line>
<if no question: 2-3 sentences on what the whole directory does>
```

**Step 6 — Offer drill-down:**
"Want me to read any file in full? Name it or ask a question: `/reader /path/to/dir/ 'question'`"

---

### Directory QA (with question)

Trigger: `/reader /path/to/dir/ "What does X do?"` or `/reader /path/to/dir/ "find all places where Y is used"`

Same workflow as above, but:
- Each file subagent uses the QA prompt: "Does this file contain information about `<question>`? If yes, extract the relevant content with line numbers. If no, respond with NO_MATCH."
- Only files that return content (not NO_MATCH) are included in the final answer
- Final synthesis: answer the question citing specific files and line numbers

---

### Skip rules (same as `--index` mode)

Directories skipped: `.git`, `node_modules`, `__pycache__`, `.venv`, `vendor`, `build`, `dist`, `target`, `.reader-index`, `Pods`, `DerivedData`

Files skipped:
- Hidden files (`.name`) except `.env`, `.gitignore`, `.editorconfig`
- Binary without text content (detected by null bytes)
- Files > 100MB
- Extensions: `.pyc`, `.pyo`, `.class`, `.o`, `.so`, `.lock`

---

### Help reference update

```
/reader /path/to/dir/              Summarize all files recursively, grouped by folder
/reader /path/to/dir/ "question"   Answer a question across all files in the directory
```



