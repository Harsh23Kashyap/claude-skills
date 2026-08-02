---
name: weekly-update
version: 2.0.0
description: |
  Write and publish weekly status updates to Confluence. Asks for work details
  one topic at a time, generates a formatted table, cleans AI patterns, and
  pushes to the team's weekly summary page after approval.
allowed-tools:
  - Read
  - Write
  - Edit
  - Bash
  - Grep
  - Glob
  - AskUserQuestion
  - mcp__confluence-sd__get_confluence_page
  - mcp__confluence-sd__search_confluence
  - mcp__confluence-sd__update_confluence_page
---

# Weekly Update: Confluence Status Publisher (v2)

Automate your weekly status update. Auto-populates from git history and handoff
docs, gathers remaining details via menu, cleans AI patterns, and publishes.

## Usage

```
/weekly-update                       # start for current week
/weekly-update week 17               # specific week
/weekly-update help                  # show how this works
```

## Help Handler

If input is `help`, print this and stop:

```
/weekly-update — Confluence Weekly Status

Publishes your weekly update to the BLR Netsim Framework Summary page.

PROCESS
  1. Determine the week (auto or specified)
  2. Find the Confluence page
  3. Auto-populate topics from git commits + handoff docs
  4. Gather remaining details via menu-driven Q&A
  5. Match existing page structure
  6. Clean + humanize text
  7. Preview for approval
  8. Publish via Confluence MCP
  9. Save history locally

AUTO-POPULATE
  Scans git log for commits by "Harsh Kashyap" in the last 7 days
  across repo paths you specify. Also checks HANDOFF.md files.
  You confirm/edit the auto-populated topics instead of typing from scratch.
```

---

## Constants

```
SPACE_KEY:        WCMS
PARENT_PAGE_ID:   8485540429
SECTION_START:    "1. Harsh Kashyap"
SECTION_END:      "2. Mani Viswanathan"
```

---

## Step 1 — Determine the week

1. Run `date +%V` to get the current ISO week number.
2. Calculate the Mon-Fri date range for that week using the reference table below.
3. If the user said "weekly update for week N", use week N instead.
4. Confirm with the user:
   > "This is Week {N} ({Mon date} - {Fri date}). Correct?"
5. Wait for confirmation before proceeding.

### ISO week reference (2025-2026)

| Week | Year | Mon      | Fri      |
|------|------|----------|----------|
| 49   | 2025 | Dec 1    | Dec 5    |
| 50   | 2025 | Dec 8    | Dec 12   |
| 51   | 2025 | Dec 15   | Dec 19   |
| 1    | 2026 | Dec 29   | Jan 2    |
| 2    | 2026 | Jan 5    | Jan 9    |
| 3    | 2026 | Jan 12   | Jan 16   |
| 4    | 2026 | Jan 19   | Jan 23   |
| 5    | 2026 | Jan 26   | Jan 30   |
| 6    | 2026 | Feb 2    | Feb 6    |
| 7    | 2026 | Feb 9    | Feb 13   |
| 8    | 2026 | Feb 16   | Feb 20   |
| 9    | 2026 | Feb 23   | Feb 27   |
| 10   | 2026 | Mar 2    | Mar 6    |
| 11   | 2026 | Mar 9    | Mar 13   |
| 12   | 2026 | Mar 16   | Mar 20   |
| 13   | 2026 | Mar 23   | Mar 27   |
| 14   | 2026 | Mar 30   | Apr 3    |
| 15   | 2026 | Apr 6    | Apr 10   |
| 16   | 2026 | Apr 13   | Apr 17   |
| 17   | 2026 | Apr 20   | Apr 24   |
| 18   | 2026 | Apr 27   | May 1    |
| 19   | 2026 | May 4    | May 8    |
| 20   | 2026 | May 11   | May 15   |

If the week is not in this table, calculate the dates:
```bash
# Monday of ISO week N in year YYYY:
date -j -f "%Y %V %u" "$YYYY $N 1" "+%b %-d"
# Friday:
date -j -f "%Y %V %u" "$YYYY $N 5" "+%b %-d"
```

---

## Step 2 — Find the Confluence page

### 2a. Check known page IDs first

| Week | Year | Page ID    |
|------|------|------------|
| 49   | 2025 | 8485540431 |
| 50   | 2025 | 8497516249 |
| 51   | 2025 | 8531248158 |
| 2    | 2026 | 8567527523 |
| 3    | 2026 | 8579012564 |
| 4    | 2026 | 8601027076 |
| 5    | 2026 | 8631947465 |
| 6    | 2026 | 8641308697 |
| 7    | 2026 | 8662310182 |
| 8    | 2026 | 8687112689 |
| 9    | 2026 | 8705810472 |
| 10   | 2026 | 8737110312 |
| 11   | 2026 | 8765446128 |
| 12   | 2026 | 8763306090 |
| 13   | 2026 | 8812235195 |
| 14   | 2026 | 8834323562 |
| 15   | 2026 | 8834323564 |
| 16   | 2026 | 8836535154 |
| 17   | 2026 | 8882932511 |
| 18   | 2026 | 8903832722 |
| 19   | 2026 | 8924902313 |
| 20   | 2026 | 8953233921 |

If the week is in this table, use the page ID directly.

### 2b. CQL search fallback

If the week is not in the table, search:

```
space = "WCMS" AND title ~ "Weekly Summary Week {N} - {YYYY}" AND ancestor = 8485540429
```

Use `mcp__confluence-sd__search_confluence` with this CQL.

### 2c. Fetch the page

Use `mcp__confluence-sd__get_confluence_page` with:
- `page_id`: the ID from 2a or 2b
- `include_metadata`: true
- `output_format`: "storage" (need raw XML for surgical edits)

**Record the version number** from the metadata — required for the update call.

### 2d. Verify section exists

Search the storage format body for `1. Harsh Kashyap`. If not found:
- Show the user what's around any "Harsh" text in the page
- Ask the user to confirm the section boundaries
- Do not proceed until boundaries are confirmed

### Error: Page not found

Tell the user: "No page found for Week {N}. The team lead creates these pages —
check with them." Do NOT create a new page.

---

## Step 3 — Auto-populate + gather work details

### 3a. Repo paths (always scan)

Always scan these repos without asking:

```
/Users/harshkashyap/workspace/GreenFieldv2
/Users/harshkashyap/workspace/xL1AI-main
```

If the user specifies additional paths in the `/weekly-update` arguments,
add those to the scan list as well. Work topics are not limited to these
repos — the user may have done work outside git (reviews, meetings, etc.),
so still ask if there are additional topics after presenting git results.

### 3b. Scan git history

For each repo path:
```bash
cd <repo_path> && git log --author="Harsh Kashyap" --since="7 days ago" --oneline --no-merges 2>/dev/null
```

Group commits by topic/branch. Extract:
- Branch names as potential topic names
- Commit messages as potential bullets
- Files changed as context

### 3c. Scan for HANDOFF.md

Check each repo path and the home directory for HANDOFF.md:
```bash
find <repo_path> -name "HANDOFF.md" -maxdepth 2 2>/dev/null
```

If found, read the "Current state" and "What worked" sections for additional context.

### 3d. Present auto-populated topics

Show what was found:
```
Based on your git activity and handoff docs this week:

1. PCD Scheduler — 8 commits (BWP config, TTI loop, unit tests)
2. xL1AI Testcases — 3 commits (spec generation, XML config)
3. Claude Code Skills — 5 commits (UI skill, brainstorm, humanizer)

Does this look right? I'll ask for details on each.
```

Use `AskUserQuestion`:
```
header: "Topics"
question: "Are these the right topics for this week?"
options:
  - Yes, ask me about each one
  - Add more topics — I'll list them
  - Remove some — I'll say which
  - Start from scratch — ignore git history
```

### 3e. Gather details per topic (menu-driven)

For each topic, use `AskUserQuestion`:

```
header: "Status"
question: "What's the status of {topic}?"
options:
  - Done — completed this week
  - In Progress — still working on it
  - Blocked — waiting on something
```

Then ask for bullet points (plain text is fine here — these need to be typed):
> "What are the key bullets for {topic}? (2-5 points)"

### 3f. Links and leave

```
header: "Links"
question: "Any links to include?"
multiSelect: true
options:
  - Radar links (rdar://)
  - Gerrit links
  - Confluence page links
  - No links this week
```

```
header: "Leave"
question: "Any leave or vacation this week?"
options:
  - No leave
  - Partial leave — I'll specify the days
  - Full week off
```

---

## Step 4 — Match existing page structure

**Do NOT use a hardcoded template.** Table structure varies between weeks.
Always match the structure already on the page from Step 2c.

### Known structure variants

**Variant A (e.g., Week 4):** `Topic | Sub Topic | Status`
- 3 columns: topic name, sub-topic name, status + bullets in one cell
- Bullets use `<span>` with `<br />` separators
- Status is bold at the top of the third cell, bullets follow below
```xml
<td><strong style="text-decoration: none;">In Progress</strong><br style="text-decoration: none;" />
<span style="text-decoration: none;color:var(--ds-text,#000000);">• bullet one</span><br style="text-decoration: none;" />
<span style="text-decoration: none;color:var(--ds-text,#000000);">• bullet two</span></td>
```

**Variant B (e.g., Week 8):** `Key Topic | Status | Summary`
- 3 columns: topic name, status in its own cell, bullets in summary cell
- Bullets use `<p>` tags per line
```xml
<td><p>• bullet one</p><p>• bullet two</p></td>
```

### How to match

1. Read the existing table headers from the fetched storage format
2. Read how other people's rows are structured on the same page
3. Match the column layout, tag structure, and bullet format exactly
4. If the section is empty (no table), use whatever structure the rest of
   the page uses — copy from the nearest filled-in section

### Link formats

**Radar:**
```xml
<a href="rdar://{NUMBER}">rdar://{NUMBER}</a>
```

**Gerrit:**
```xml
<a href="https://gerrit.sd.apple.com/c/{PATH}">https://gerrit.sd.apple.com/c/{PATH}</a>
```

**Confluence page (same space):**
```xml
<ac:link><ri:page ri:content-title="{PAGE_TITLE}" /></ac:link>
```

---

## Step 5 — Clean and humanize

Run two passes on the bullet text only. Do NOT touch XML structure, tag
attributes, or non-English content (radar numbers, gerrit URLs, page titles).

### Bullet writing rules

When auto-generating bullets from git commits, apply these rules:
- No line counts, iteration counts, or file counts ("1,229 lines", "10-iteration", "11 errors across 6 files")
- No section/chapter numbers ("S2.9-S2.12", "S3", "H4.4")
- No version progression arrows ("v1.0e→v1.0g") — just state what was done
- No AI tooling references ("via parallel agent team", "via /spawn-team")
- No repo internals ("unified docs/", "15 READMEs", "PROJECT_STATUS.md")
- Use full product names ("GreenField" not "GF2")
- Keep bullets concise and outcome-focused — what was delivered, not how

### Pass 1: /clean-slop

Strip AI writing patterns from the bullet text:
- Remove filler phrases ("In order to", "It is important to note")
- Remove AI vocabulary ("crucial", "comprehensive", "robust", "leverage")
- Remove excessive hedging
- Remove sycophantic/promotional language
- Keep technical terms, proper nouns, and numbers intact

### Pass 2: /humanizer (formal mode)

Read `/Users/harshkashyap/Documents/Voice_Profile/voice-profile.md` first.

Apply formal mode humanization:
- Direct and specific, no fluff
- Short to medium sentences, one idea at a time
- No AI vocabulary
- Keep technical accuracy

**Only modify English text inside `<p>` bullet tags.** Preserve all XML
structure verbatim. Do not reformat, re-indent, or alter any tag attributes.

---

## Step 6 — Preview

Render the content as a markdown table matching the page's column layout:

```markdown
## Week {N} Update Preview

| Topic | Sub Topic | Status |
|-------|-----------|--------|
| **{Topic}** | **{Sub Topic}** | **{Status}**<br>• bullet 1<br>• bullet 2 |
```

Adapt columns to match the actual page structure (see Step 4 variants).
Include any links rendered as markdown links below the table.

Ask: "Does this look right? Say 'yes' to publish, or tell me what to change."

**Loop:** If the user requests changes, modify accordingly, re-preview, and ask
again. Repeat until the user says yes. The user may request structural changes
(rename topic, add/remove rows) — these are fine as long as only Harsh's section
is affected.

---

## Step 7 — Publish

### 7a. Build per-bullet edits (preferred method)

**Do NOT attempt full-section find/replace.** Unicode characters (bullet `•`,
em dash `—`, curly quotes) cause encoding mismatches between the fetched storage
format and the MCP edit tool's string matching.

Instead, build one edit per changed bullet. Find the **plain English text only**
(no XML tags, no special characters at the start). Each find string must be
unique in the page.

Example edit list:
```json
[
  {"find": "Configured and debugging Mac development environment for standalone operation (eliminating Linux dependency)",
   "replace": "Setting up Mac dev environment for standalone operation, no Linux dependency"},
  {"find": "Initial DIYA download performance issues (first-time download)",
   "replace": "Ran into DIYA download performance issues on first-time download"}
]
```

If a find string is not unique, add surrounding XML context to disambiguate —
but keep special characters out of the find text where possible.

**Known unmatchable elements:** `<ac:link>` tags and their contents cannot be
matched in find text. Find the plain text adjacent to the link instead.

### 7b. For new sections (empty page)

When Harsh's section is completely empty (no table yet), use a single edit:
- Find: the empty section marker (e.g., just the heading `<p><span...>1. Harsh Kashyap</span></p>`)
- Replace: the heading + full table from Step 4

### 7c. Update the page

Use `mcp__confluence-sd__update_confluence_page` with:
- `page_id`: from Step 2
- `edits`: array of per-bullet find/replace operations from 7a
- `minor_edit`: true
- `version_message`: "Updated Harsh Kashyap weekly summary for Week {N}"

**Track the version number.** After each successful update, increment the version
by 1. If the user requests follow-up edits (rename topic, fix a bullet) in the
same session, use the new version number. Do not re-fetch unless there's an error.

### 7d. Structural edits (rename topic, add/remove rows)

For changes beyond bullet text (renaming a topic, changing status, etc.):
- Find the specific XML element using surrounding tags for uniqueness
- Example: to rename "MAF" → "Genie Pharos", find
  `<strong style="text-decoration: none;">MAF</strong>` and replace
- The XML context makes the find unique even when the plain text isn't

### 7e. Vacation / Team Updates section

If the user reported leave or vacation in Step 3, also update the "Vacation
Planned" section at the bottom of the page.

The section looks like:
```xml
<p><strong>Vacation Planned: <br /></strong>1. Harsh (on Leave)-Thursday </p>
```

- If Harsh is already listed: find the existing line and replace with updated info
- If Harsh is not listed: find `Vacation Planned:` and append after the last
  numbered entry (or add as `1.` if no entries exist)
- Format: `{N}. Harsh ({leave type})-{day(s)}`
  - Examples: "Harsh (on Leave)-Thursday", "Harsh (WFH)-Monday, Friday",
    "Harsh (on Leave)-Monday to Wednesday"
- If no leave this week: remove any existing Harsh entry from the vacation list

### 7d. Handle errors

| Error | Action |
|-------|--------|
| **Version conflict** | Re-fetch the page (Step 2c), get the new version number, re-extract find_text from the fresh content, retry the update. |
| **Find text matches multiple times** | Add more surrounding context (include the preceding heading or following section header) to make the match unique. |
| **Find text not found** | The page was edited since fetch. Re-fetch and re-extract. If the section structure changed, show the user the current storage format and ask for guidance. |

### 7e. Confirm success

On success, tell the user:
> "Published. Check the page: https://confluence.sd.apple.com/pages/viewpage.action?pageId={PAGE_ID}"

### 7f. Update known page IDs

If this week's page ID was NOT in the table in Step 2a, add it by editing
this SKILL.md file — append a new row to the known page IDs table.

---

## What this skill does NOT do

- **No page creation** — the team lead creates pages
- **No editing other people's sections** — only touches "1. Harsh Kashyap"
  section and Harsh's entry in "Vacation Planned"
- **No full page replacement** — always uses surgical find/replace edits
- **No auto-publishing** — always shows a preview and waits for explicit approval
- **No content generation without input** — every bullet comes from the user or git
- **No multi-week batch updates** — one week at a time

---

## Step 8 — Save history locally

After successful publish, save the raw update locally for future reference:

```bash
mkdir -p ~/.claude/weekly-updates
```

Write `~/.claude/weekly-updates/week-{N}-{YYYY}.md`:
```markdown
# Week {N} ({Mon} - {Fri})

## Topics
| Topic | Status | Bullets |
|-------|--------|---------|
| {topic} | {status} | {bullets} |

## Links
- {links}

## Leave
- {leave info or "none"}

## Published
- Page ID: {page_id}
- Published: {timestamp}
```

**Why:** Next week's `/weekly-update` can check last week's "In Progress" topics
to ask "Is {topic} still in progress or done now?" — smarter auto-population.

Also useful for `/levelup` to reference what was worked on when mining for feedback.
