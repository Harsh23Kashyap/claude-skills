---
name: summarise
description: Produces a complete, structured summary of the current Claude session — everything discussed, every file created or modified, every decision made and why, and any open threads. Use at the end of a session to create a handoff document, or mid-session to reorient after a long thread. Output is formatted so it can be pasted directly into a notes file or the start of a new session.
allowed-tools:
  - Read
  - Glob
  - Grep
---

# Session Summariser

Reconstruct everything that happened in this conversation and produce a dense, structured summary. The goal is: someone reading this summary — including the same person tomorrow — should be able to pick up exactly where this session left off without re-reading the conversation.

---

## What to Capture

Work through the full conversation history and extract every meaningful event. Do not skip over anything that involved a decision, a file change, a finding, or an unresolved question.

---

## Output Structure

Produce the summary in this exact format:

---

### Session Summary — [Today's Date]

#### One-Line Summary
> A single sentence describing what this session accomplished overall.

---

#### What We Worked On

A chronological narrative of the session's progression. Write in plain, direct prose — not bullet points. Aim for 3–6 sentences that capture the flow: what we started with, what evolved, what we ended on.

---

#### Files Created or Modified

For every file touched (created, edited, or deleted), list:

```
[ACTION] path/to/file
         What changed and why (one line)
```

Actions: CREATED / MODIFIED / DELETED

If no files were changed, write: *(No files modified this session)*

---

#### Decisions Made

For each meaningful decision (architecture choice, approach selection, tool/library picked, design tradeoff resolved):

**[Decision title]**
- Chose: [what was chosen]
- Over: [what was considered but rejected]
- Because: [the actual reason — not just "it's better"]

---

#### Key Concepts Introduced or Explained

Any non-trivial concept that was explained, defined, or clarified in this session — useful for someone still building their knowledge in the area. Format:

- **[Concept]:** One sentence on what it is and why it matters in context.

Only include concepts where a meaningful explanation was given, not just mentioned in passing.

---

#### Commands and Tools Worth Remembering

Any shell commands, tool invocations, sanitizer flags, tshark filters, pytest patterns, or code snippets that are reusable beyond this session:

```bash
# [What it does]
[command]
```

---

#### Open Questions and Unfinished Threads

Things that came up but weren't fully resolved, or follow-up tasks that were identified but not acted on:

- [ ] [What the open question or task is]
- [ ] [And any relevant context that makes it easier to pick up]

If everything was resolved, write: *(No open threads)*

---

#### Good Starting Prompt for Next Session

Write a ready-to-paste prompt that the user could send at the start of the next Claude session to instantly restore context:

```
[Context from last session: paste this at the start of a new session]

Last session we [one-sentence summary]. We [second key thing].

Files changed:
- [file1] — [what it does]
- [file2] — [what it does]

Picking up from: [where we left off or what to work on next]
```

---

## Tone and Completeness Rules

- Be specific. "Created an agent file" is useless. "Created `~/.claude/agents/cpp-debugger.md` — a subagent prompt for root-causing C/C++ memory bugs, UB, and race conditions" is useful.
- Capture the *why* behind decisions, not just the *what*. The reason a choice was made is the part most likely to be forgotten.
- Don't editorialize or praise. Just report what happened.
- If a concept was explained multiple times or in increasing depth, capture the final, clearest version.
- If there were corrections mid-session (user pushed back, approach was revised), include what changed and why — these are the most valuable things to remember.
- The "Good Starting Prompt" section should be immediately usable — write it in the user's voice, not as a description of what they'd say.
