---
name: expert
version: 1.0.0
description: |
  Be an expert in any topic related to your current research. Use this skill to store, search, and access knowledge across all the research topics you're working on.
  This works for any skill or research topic. Provide the topic and notes, and the skill saves them to memory for reuse in later sessions.
  Writes into ~/.claude/memory/expert/ so knowledge is available in every session.
  Trigger: /expert --add, /expert --search, /expert --show, /expert --read, /expert --cleanup
allowed-tools:
  - Read
  - Write
  - Edit
  - Bash
  - Glob
  - AskUserQuestion
argument-hint: "--add | --search <query> | --show | --read <name> | --cleanup | help"
---

# /expert — Knowledge Store

One command to save, find, and browse everything you know across sessions.
Use it for any research topic: provide the topic and notes, then save with `--add`.
All entries live in `~/.claude/memory/expert/` — the same folder CLAUDE.md loads at the start of every session.

## Usage

```
/expert --add [optional note]    # save something from this session to memory
/expert --search <query>         # search across all memory
/expert --show                   # list everything stored
/expert --read <name>            # read a specific entry
/expert --cleanup                # remove stale INDEX entries
/expert help                     # this help text
```

## Auto-Reference with /knowledge

Use `/expert` and `/knowledge` together automatically when relevant:

1. If a note is codebase-specific (file paths, modules, APIs, architecture), check `<workspace-root>/.claude/knowledge_graph.md` first.
2. If the graph has related entries, include a short `Related graph entries` block in the saved note.
3. If the graph does not have the topic yet, suggest running `/knowledge learn <path>` after saving.
4. During `--show` and `--read`, if a memory entry mentions code files/modules, offer to fetch the matching graph entry.

This keeps research memory (`~/.claude/memory/expert/`) and code knowledge (`.claude/knowledge_graph.md`) linked.

## Universal Memory Store (All Assistants)

Use one canonical memory location across Claude, Cursor, Gemini, OpenCode, Codex, and others:

- Canonical root: `~/.claude/memory/expert/`
- Canonical active index: `~/.claude/memory/expert/INDEX.md`
- Canonical archive: `~/.claude/memory/expert/archive/`

Never create or maintain per-tool expert indexes. Always read/write the canonical index above.

## Help Handler

If input is `help`, print this and stop:

```
/expert — Knowledge Store

Saves and retrieves knowledge across sessions.
Everything lives in ~/.claude/memory/expert/.

MODES
  --add [note]       Extract key info from this session and save it
  --search <query>   Grep across all memory files, return excerpts
  --show             List all indexed entries with one-line descriptions
  --read <name>      Read a specific file or entry by name
  --cleanup          Reconcile INDEX.md with actual files (remove stale rows)
  help               This help text

STORAGE
  ~/.claude/memory/expert/          individual topic files
  ~/.claude/memory/expert/INDEX.md  fast index — one line per entry
```

---

## Memory root

```
MEMORY_ROOT=~/.claude/memory/expert
INDEX=$MEMORY_ROOT/INDEX.md
ARCHIVE_DIR=$MEMORY_ROOT/archive
ARCHIVE_INDEX=$ARCHIVE_DIR/INDEX.md
```

Always resolve `~` to the absolute path when using Bash.

## Memory format and doctrine

The fresh-session test (apply to every candidate save): would a fresh
session tomorrow behave differently — act wrong, waste time, or ask
the user again — if it did not know this? Yes = durable, save it.
No = ephemeral, skip. Bias is **precision over recall**: a missed fact
self-heals (it comes up again), noise does not (it bloats every future
session).

The seven categories of memory (every save names one):

1. **state-change** — a stored fact stopped being true
2. **decision** — X chosen over Y with a reason future work must respect
3. **correction** — the user fixed your behavior. Highest value. Never lose one.
4. **entity** — a new durable person, project, tool, or pointer (path, URL, where a credential lives — the location only, never the value)
5. **procedure** — a hard-won how-to that will recur
6. **preference** — how the user revealed they like things done
7. **thread-state** — where an ongoing effort stands (decays, so it goes in log, not facts)

Format rules (apply to every save):

- **One fact per line.** Update in place. Newest wins. Never append a contradicting line.
- **Absolute dates** (YYYY-MM-DD). Never relative ("yesterday", "last week").
- **No secrets.** Store pointers to where they live, never the values.
- **No LLM artifacts** in what you write: no em-dashes (—), semicolons (;), arrows (→), or curly quotes. Use hyphens, periods, and straight quotes.
- **Link related memories** with `[[name]]` (wiki-style cross-references).
- **Bump the `updated:` date** on any file you change.

---

## --show mode

1. Check if `$INDEX` exists. If not, create it (see "Bootstrapping INDEX.md" below).
2. Read `$INDEX` and print its contents as a formatted list.
3. Also show a count: "N entries across M files."

---

## --search mode

Query is everything after `--search`.

1. Run:
   ```bash
   grep -rn --include="*.md" -i "<query>" ~/.claude/memory/expert/
   ```
2. For each match, show: filename, line number, and ~3 lines of context around the hit.
3. Group results by file.
4. If 0 matches, say so clearly and suggest `--show` to browse.
5. Offer: "Want me to read the full entry for any of these?"

---

## --read mode

Name is everything after `--read`. It can be a filename stem (without `.md`), a partial name, or a section heading.

1. Try to match against filenames in `~/.claude/memory/expert/` — exact match first, then partial.
2. If ambiguous (multiple matches), use `AskUserQuestion` to let the user pick.
3. Read and display the matched file.

---

## --add mode

This is the most important mode. The goal: extract what's worth saving from the current session without making the user re-explain it.

### Step 1 — Understand what to save

Respect scope. If the user said "only save X" or "nothing else" earlier in the session, treat that as a hard boundary — don't propose saving things outside that scope even if they seem useful.

Look at the conversation context:
- What commands or scripts were run?
- What was learned or discovered (architecture, config, debug findings)?
- What did the user explicitly want saved (e.g., "save this TECLI script")?
- If the user passed a note after `--add`, use that as the primary signal.
- If the note references code modules/files, also scan `.claude/knowledge_graph.md` for related entries.

### Step 2 — Draft the entryWrite a clean markdown entry in this format:

```markdown
## <Title>

**Added**: <YYYY-MM-DD>
**Tags**: <comma-separated tags from: scripts, architecture, debug, setup, Confluence, TECLI, pcd, commands, research>

<content — concise, copy-paste-ready. Commands in fenced code blocks. Observations as prose.>

### Related graph entries (optional)
- <module/file from .claude/knowledge_graph.md> — <why related>
```

Keep it tight. No padding. If it's a command, include the exact command. If it's an observation, one clear paragraph.

### Step 3 — Confirm with the user

Before confirming, run a deduplication check:
```bash
grep -ri "<key terms from the entry>" ~/.claude/memory/expert/
```
If ≥50% of the content is already covered in an existing file, tell the user and ask whether to append, merge, or skip — don't silently create a duplicate.

Use `AskUserQuestion`:
```
header: "Save to memory"
question: "Save this to memory?"
options:
  - Save — looks good
  - Edit title — let me rename it
  - Different file — put it somewhere else
  - Discard — don't save
```

Show the drafted entry above the question so the user can read it.

### Step 4 — Choose where to write

**Append to existing file** if the content clearly fits an existing topic:
- Setup commands → `setup_guide.md`
- Architecture observation → `team_architecture.md`
- New TC or codebase path → `codebase.md`

**Create a new file** if it's a genuinely new topic (e.g., `tecli_scripts.md`, `genie_debug_tricks.md`, `pcd_config_notes.md`). Use a short, lowercase, underscore-separated filename.

### Step 5 — Write and index

1. Append the entry to the chosen file (or write the new file).
2. Append a line to `INDEX.md`:
   ```
   - [Title](filename.md) — one-line summary · tags: x, y
   ```
3. Confirm to the user: "Saved to `~/.claude/memory/expert/<filename>.md`."

---

## --cleanup mode

Trigger this mode when the user says things like "expert clean up", "clean expert memory", "remove stale expert index entries", or runs `/expert --cleanup`.

Goal: reconcile expert memory without hard deletion.

- Keep active notes in `INDEX.md`
- Move stale or invalid notes to `archive/`
- Keep one universal index for all assistants

1. Ensure `MEMORY_ROOT` exists. If not, report "No expert memory found." and stop.
2. Ensure `ARCHIVE_DIR` exists (`mkdir -p`).
3. If `INDEX.md` is missing, run bootstrapping and stop.
4. Parse active rows in `INDEX.md` using pattern `- [Title](filename.md)`.
5. For each indexed file:
   - If the markdown file is missing, remove that row from active `INDEX.md` and report as stale-index-only.
   - If file exists, inspect project-path references inside the markdown.
6. Path-reference validation for each existing note:
   - Detect explicit paths from fields/lines like: `Project:`, `Workspace:`, `Repo:`, `Path:`, `Root:`.
   - Also detect absolute filesystem paths like `/Users/...`.
   - If at least one referenced project/workspace path is found and none exist on disk, archive the note.
7. Archiving behavior (never hard delete):
   - Move note from `MEMORY_ROOT/<file>.md` to `ARCHIVE_DIR/<file>.md`.
   - Remove the row from active `INDEX.md`.
   - Append/update row in `ARCHIVE_INDEX` with reason `workspace missing`.
8. Duplicate handling:
   - In active index, if multiple rows point to the same file, keep first and remove others.
   - In archive index, keep one row per file.
9. Sort active rows alphabetically by filename and rewrite `INDEX.md`.
10. If active index is empty, keep:

```markdown
# Memory Index
```

11. Report summary:
   - stale rows removed (file missing)
   - notes archived (workspace/path missing)
   - duplicate rows removed
   - active entries remaining
   - archive entries total

Cleanup mode is idempotent. Running it repeatedly should not create churn.

Recommended Bash checks:

```bash
MEMORY_ROOT=~/.claude/memory/expert
INDEX="$MEMORY_ROOT/INDEX.md"

# list indexed links
grep -E "^- \[[^]]+\]\([^)]+\.md\)" "$INDEX"

# list current markdown files
ls "$MEMORY_ROOT"/*.md

# detect absolute paths referenced by a note
grep -Eo "/Users/[^ )\"]+" "$MEMORY_ROOT/<filename>.md"
```

If cleanup removes everything from active index, keep `INDEX.md` with just the title:

```markdown
# Memory Index
```

---

## Bootstrapping INDEX.md

If `INDEX.md` doesn't exist, create it from the existing files:

Read each `.md` file in `~/.claude/memory/expert/` (skip `INDEX.md` itself), extract the frontmatter `description` or the first `#` heading + first paragraph, and write one line per file:

```markdown
# Memory Index

- [XL1 Team Architecture](xl1_team_architecture.md) — component map: DIYA boundary, PCD, modem stack
- [XL1 Setup Guide](xl1_setup_guide.md) — workspace creation, genie.py commands, log locations
- [XL1 Codebase](xl1_codebase.md) — key paths, TC source files, all available TCs, sub-component roles
```

---

## What not to save

- **The work product itself** (code, drafts, deliverables — they live in the project, not in memory)
- **Steps taken on a one-off task** (debugging paths, dead ends)
- **Anything already in memory** — update the existing line in place; never duplicate
- **Options discussed but not decided** — wait for the decision
- **Secrets of any kind** — store pointers to where they live, never values
- **Raw log dumps** (too large, low signal)
- **Temporary state** that won't matter next session
- **Ephemera that fails the fresh-session test** — if a fresh session wouldn't behave differently without it, skip
