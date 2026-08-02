---
name: handoff
version: 3.0.0
description: Write a continuation document so the next agent can pick up where this one left off. Use when context is filling up, switching tasks, or ending a session with unfinished work.
allowed-tools:
  - Read
  - Write
  - Edit
  - Glob
  - Grep
  - Bash
  - AskUserQuestion
---

# Handoff: Session Continuation (v3)

Write a forward-looking continuation document so the next agent session can pick up instantly.

## Usage

```
/handoff                    # full handoff (auto-populates from state)
/handoff --quick            # just next steps + key files (minimal)
/handoff --team             # multi-agent handoff with per-teammate status
/handoff help               # show modes
```

## Help Handler

If input is `help`, print this and stop:

```
/handoff — Session Continuation (v3)

Writes HANDOFF.md with everything the next agent needs to continue.
Auto-populates from git, tasks, files, and environment.

MODES
  (default)     Full handoff: goal, state, decisions, questions, blockers,
                approaches, commands, files, links, memory, next steps
  --quick       Minimal: next steps + key files only (~20 lines)
  --team        Multi-agent: per-teammate status + shared state

OUTPUT
  Writes to ./HANDOFF.md in current working directory
  Prints paste-ready prompt for the next session
```

---

## Mode Detection

If no flag, default to full mode. Parse `--quick` or `--team` from args.

---

## Step 0: Auto-Populate from State

Before writing anything, gather context automatically:

```bash
# Git state
git branch --show-current 2>/dev/null
git status --short 2>/dev/null
git log --oneline -5 2>/dev/null
git diff --stat 2>/dev/null

# Environment
echo $PWD
```

Also check:
- **Task list**: read any active tasks (TaskList) for in-progress/pending items
- **Recent errors**: scan last few tool results for failures or blocked actions
- **Open files**: which files were read/edited this session (from conversation)
- **Knowledge graph (v3, preferred)**: check if `.claude/knowledge/repo_map.md` exists and read it; if not, also check for the legacy `.claude/knowledge_graph.md` at the repo root (v2 hand-maintained) but flag it as obsolete
- **Memory**: check if `.claude/projects/*/memory/MEMORY.md` has relevant entries
- **Approach notes**: check for `.claude/thoughts/` or `approach_notes/`

---

## Full Mode (Default)

Write `HANDOFF.md` with these sections. All sections are always present. If a section has nothing to report, write "None." on one line.

```markdown
# Handoff
> Written: YYYY-MM-DD HH:MM | Branch: {branch} | Dir: {pwd}

## Goal
What we're trying to accomplish. One paragraph, no fluff.

## Current state
- **Done:** what's completed
- **In progress:** what's partially done
- **Blocked:** what's stuck and why

## Decisions made
| Decision | Why | Alternatives rejected |
|----------|-----|----------------------|
| Chose X over Y | reason | Z (too slow), W (incompatible) |

Capture the reasoning behind non-obvious choices. Each row should help
the next agent understand WHY, not just WHAT.

## Open questions
- [ ] Hypothesis: {untested idea} — worth investigating because {why}
- [ ] Unknown: {thing we don't know yet} — matters for {what}
- [ ] Hunch: {suspicion} — evidence so far: {what points here}

Checkboxes so the next agent can mark them resolved.

## Blockers & dependencies
| What | Who/Where | Status |
|------|-----------|--------|
| PR #123 review | @person | waiting |
| API key for X | DevOps team | requested |

Things the next agent cannot resolve alone — needs human action or
external systems.

## Environment
- **Branch:** {branch_name}
- **Uncommitted changes:** {git status summary}
- **Recent commits:** {last 3-5 relevant commits}
- **Build status:** {passing/failing/unknown}
- **Test status:** {passing/failing/not run}
- **Active processes:** {dev server, watch mode, etc. if any}

## What worked
Approaches, tools, patterns that succeeded. Be specific enough to reproduce.

## What didn't work
Dead ends and why they failed. The next agent MUST NOT repeat these.

## Commands
```bash
# Build (copy-paste ready)
{exact build command that works}

# Test
{exact test command that works}

# Deploy / other recurring commands
{any other useful commands}
```

Literal copy-paste recipes. No explanation needed beyond the comment.

## Key files
| File | Why It Matters |
|------|---------------|
| path/to/file.ts | Core logic being modified |
| path/to/test.ts | Tests for the change |

## External links
- Radar: rdar://NNNNN — {one-line context}
- PR: {url} — {one-line context}
- Confluence: {url} — {one-line context}
- Slack: {channel/thread} — {one-line context}

Links to external systems referenced during this session.

## Memory snapshot
Relevant memory entries for this work:
- {memory_name}: {one-line summary of why it matters here}

Saves the next agent from searching memory. Only include entries
directly relevant to continuing this work.

## Persistent context
- Knowledge graph: {path if exists}
- Approach notes: {path if exists}
- Design specs: {path if exists}
- Memory index: {path}

## Next steps
1. {Specific action} — verify: {how to check it worked}
2. {Specific action} — verify: {how to check it worked}
3. {Specific action} — verify: {how to check it worked}
```

### Rules
- Every line carries information. No filler ("this document serves as...").
- Next steps must be specific enough to act on without re-reading the session.
- Key files use absolute or relative paths with one-line notes.
- Environment section filled from actual git/system state, not memory.
- All sections always present — write "None." if empty.
- No hard line cap — be concise but don't sacrifice useful context.
- When overwriting an existing HANDOFF.md, sweep for content that
  belongs to the *prior* session (decisions that no longer apply,
  stale branch refs, superseded PR numbers, environment fields from a
  different branch). Replace with the current session's values; do not
  preserve stale context "for continuity" — it lies to the next agent.
  Evidence: SigNoz OSS session 2026-07-16, the `decisions`,
  `open questions`, `blockers`, `environment`, and `key files` tables
  all carried stale entries from the prior session's exporttypes PR
  #12114 work even though this session was a maintenance-only run on
  PR #12084. Caught on a re-run, but a fresh session would have
  started with misleading context.

---

## Quick Mode (--quick)

Minimal handoff, ~20 lines:

```markdown
# Handoff (Quick)
> {date} | {branch} | {pwd}

## Key files
- path/to/main.ts — what and why
- path/to/test.ts — what and why

## Next steps
1. {action} — verify: {check}
2. {action} — verify: {check}
3. {action} — verify: {check}

## What didn't work
- {dead end, 1 line each}
```

---

## Team Mode (--team)

For sessions using agent teams. Includes per-teammate status:

```markdown
# Team Handoff
> {date} | {branch} | Team: {team_name}

## Goal
{shared goal}

## Teammate status
| Name | Role | Status | Last Action | Files Owned |
|------|------|--------|-------------|-------------|
| lead | coordinator | idle | merged results | all |
| researcher | spec analysis | completed | found 3 refs | specs/ |
| implementer | code changes | in-progress | 2/4 files done | src/auth/ |

## Shared state
- {what's been decided}
- {what's still open}

## Next steps
1. {action} — assign to: {teammate or new agent}
2. {action} — assign to: {teammate or new agent}
```

---

## After Writing

Print:

```
Handoff written to: {absolute path to HANDOFF.md}

Paste this into your next session:
> Read HANDOFF.md at {absolute path} and continue from where the previous agent left off.
```

---

## Key Differences from /summarise

| | /handoff | /summarise |
|---|---------|-----------|
| Output | File (HANDOFF.md) | Stdout |
| Direction | Forward-looking (next steps) | Retrospective (what happened) |
| Failed approaches | Included (prevent repeats) | Optional |
| Environment | Git + system state snapshot | Not included |
| Decisions | Rationale + rejected alternatives | What was decided only |
| Purpose | Continue work | Record session |
