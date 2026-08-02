---
name: levelup
version: 2.0.0
description: |
  Mine the current session for feedback, corrections, and preferences the user
  gave, then propagate those learnings into skills, agents, voice-profile,
  CLAUDE.md, and auto-memory. Run at end of session or anytime.
allowed-tools:
  - Read
  - Write
  - Edit
  - Grep
  - Glob
  - Bash
  - AskUserQuestion
---

# Level Up: Session Feedback to Permanent Improvements (v2)

One command. Inventory every skill, agent, and rule file the session touched. Audit them against actual behavior. Mine for explicit feedback. Route everything to the right file. Show a diff before applying.

**Bias: precision over recall.** A missed fact is self-healing (it will come up again, and that moment is a correction). Noise is not (it bloats every future session). When unsure whether a finding is worth keeping, apply the durability test below. When unsure and important, ask briefly. When unsure and minor, skip.

## Usage

```
/levelup                    # full run (audit + mine + propose + apply)
/levelup help               # show what this skill does
```

## Help Handler

If input is `help`, print this and stop:

```
/levelup — Session Learning Extractor

Mines the current session for feedback, corrections, and preferences.
Routes learnings to skills, agents, voice-profile, CLAUDE.md, and memory.

PROCESS
  1. Inventory — what skills, agents, rules were touched
  2. Audit — compare rules against actual session behavior
  3. Mine — scan conversation for feedback signals
  4. Classify — route each finding to the right file
  5. Generate — draft updates with evidence
  6. Present — show plan, get approval via menu
  7. Humanize — auto-clean AI-sounding prose in updates
  8. Apply — edit approved files surgically
  9. Report — summarize what changed

TARGETS
  Skills:        ~/.claude/skills/{name}/SKILL.md
  Agents:        ~/.claude/agents/{name}.md
  Voice profile: /Users/harshkashyap/Documents/Voice_Profile/voice-profile.md
  Global rules:  ~/.claude/CLAUDE.md
  Memory:        ~/.claude/projects/*/memory/
```

---

## When Invoked

Run this checklist in order:

1. **Inventory** — identify every skill, agent, and rule file the session touched
2. **Audit** — read each touched file; compare its rules against actual session behavior
3. **Mine** — scan the full conversation for explicit feedback signals
4. **Classify** — route each finding (from audit + mining) to the correct target file
5. **Generate** — draft proposed updates with evidence
6. **Present** — show the grouped update plan, wait for approval
7. **Apply** — edit approved files surgically
8. **Report** — summarize what changed

---

## Step 1: Inventory the Session

Before mining for feedback, build a complete inventory of what was touched this session.

### 1a: Discover skills used

Scan the conversation for skill invocations. Look for:

- `/skillname` command patterns (e.g., `/ui`, `/catalog`, `/weekly-update`, `/clean-slop`)
- `<command-name>skillname</command-name>` markers in the conversation
- Skill tool invocations
- Any reference to a skill by name ("the ui skill", "when I ran /catalog")

List every skill that was invoked or discussed.

### 1b: Discover agents used

Scan the conversation for agent usage. Look for:

- `@agentname` references
- Agent tool spawns with `subagent_type` parameters
- Agent names in teammate messages (writer, 5g-assistant, cpp-debugger, etc.)
- References to agent behavior ("the writer agent should...", "cpp-debugger missed...")

List every agent that was invoked or discussed.

### 1c: Discover CLAUDE.md rules that were active

Check if any CLAUDE.md rules were explicitly followed, referenced, or relevant to the session's work. Note which sections of CLAUDE.md applied.

### 1d: Build the touched-files list

Compile the full list of files to audit:

```
Skills used:    ~/.claude/skills/{each-skill}/SKILL.md
Agents used:    ~/.claude/agents/{each-agent}.md
Agent memory:   ~/.claude/agent-memory/{each-agent}/MEMORY.md (if exists)
Always check:   ~/.claude/CLAUDE.md
Always check:   /Users/harshkashyap/Documents/Voice_Profile/voice-profile.md
```

---

## Step 2: Audit Touched Files Against Session Behavior

For every file in the touched-files list, **read it** and compare its rules against what actually happened in the session.

### 2a: Rule violation check

For each rule in each touched file, ask:

- Was this rule followed during the session? If not, why?
- Did Claude violate this rule? → Propose a reinforcement or rewording to make it clearer
- Did the user override this rule? → Propose removing or modifying it to match user intent

### 2b: Missing rule detection

For each skill/agent that was used, check:

- Did the session reveal a behavior gap that no existing rule covers?
- Did Claude make a mistake that could be prevented by a new rule?
- Did the user have to manually correct something that should have been automatic?
- Did the output require iteration that a rule could have prevented on the first pass?

### 2c: Stale rule detection

For each rule in each touched file:

- Does this rule still match how the user actually works?
- Did the session show the user doing the opposite of what a rule says?
- Is the rule redundant with another rule?

### 2d: Record audit findings

For each finding from the audit, record:

```
Source: [file path]
Existing rule: "[quoted rule text]" (or "none — missing rule")
Session evidence: [what happened that triggered this finding]
Proposed action: ADD / MODIFY / REMOVE
```

These audit findings merge with the mined feedback in Step 4.

---

## Step 2.5: Durability test (apply before proposing anything)

Before any finding (audit or mined) makes it to Step 5's proposal list, run it through this test:

> Would a fresh session tomorrow behave differently — act wrong, waste time, or ask the user again — if it did not know this?

- **Yes** → durable. Propose it.
- **No** → ephemeral. Drop it. Do not include in the report.

This is the primary filter. A passing signal type (Correction, Preference, etc.) is necessary but not sufficient. The finding must also pass the durability test, or it bloats every future session.

---

## Step 3: Mine the Session for Feedback

Scan the entire conversation history. Look for these seven signal types:

### Signal Types

| # | Signal | How to detect | Example |
|---|--------|---------------|---------|
| 1 | **Correction** | User says no/wrong/remove/change/stop/don't after Claude output | "No remove the emoji", "change X to Y", "thats wrong" |
| 2 | **Preference** | User states how they want things done, present or future | "I prefer tables over paragraphs", "always use grid tables", "never do X" |
| 3 | **Complaint** | Something didn't work, looked bad, or frustrated the user | "the tables look like shit", "this is unreadable", "why did you do that" |
| 4 | **What worked** | User approved something notable — not just "ok" but genuine approval | "yes thats perfect", "exactly", "this is good, keep doing this" |
| 5 | **Voice sample** | Any non-code message the user typed (every message is style data) | Typing patterns, filler words, punctuation habits, corrections style |
| 6 | **Skill-specific** | Feedback given while a skill was active or about a skill's output | Corrections during /ui, /catalog, /weekly-update, etc. |
| 7 | **Rule suggestion** | User or Claude suggested a CLAUDE.md rule and user agreed | "Should I add a rule for this?" followed by user saying yes/yeah/do it |

### Detection approach

Walk through the conversation chronologically. For each user message:

- Check if it follows Claude output and corrects, rejects, or refines it → Correction
- Check if it contains "always", "never", "prefer", "I want", "from now on", "going forward", "make sure" → Preference
- Check if it contains negative sentiment about output quality → Complaint
- Check if it's enthusiastic approval of a specific technique or pattern → What worked
- Check if a skill was active (look for skill invocation markers) and the message relates to that skill's output → Skill-specific
- Check if a CLAUDE.md rule was proposed and accepted → Rule suggestion
- Always: capture the raw text as a voice sample candidate

### What to extract for each finding

```
Signal type: [type]
User's exact words: "[quoted message]"
Context: [what Claude did/said right before]
Active skill: [skill name, if any]
Proposed learning: [what rule or update this implies]
```

---

## Step 4: Classify Each Finding by Target File

Merge findings from Step 2 (audit) and Step 3 (mining). Then route each to its target file.

Route each finding to the file it should update:

| Feedback about... | Target file | Section hint |
|-------------------|-------------|-------------|
| How a specific skill behaved | `~/.claude/skills/{skill}/SKILL.md` | Add to rules or "What This Skill Does NOT Do" |
| How a specific agent behaved | `~/.claude/agents/{agent}.md` | Add to behavior instructions |
| Writing style / voice patterns | `/Users/harshkashyap/Documents/Voice_Profile/voice-profile.md` | Add to Patterns or Raw Samples |
| Global workflow rules | `~/.claude/CLAUDE.md` | Add to the appropriate existing section |
| Agent-specific memory | `~/.claude/agent-memory/{agent}/MEMORY.md` | Append as learned pattern |
| Project facts, references, user profile | `~/.claude/projects/*/memory/` | Route to auto-memory system |

### Routing rules

- If feedback was given while a skill was running, route to that skill's SKILL.md
- If feedback mentions a skill by name, route to that skill
- If feedback mentions an agent by name, route to that agent's file
- If feedback is about writing style or voice, route to voice-profile.md
- If feedback is a general workflow rule ("always do X"), route to CLAUDE.md
- If feedback reveals a project fact, reference link, or user preference that should persist across sessions, route to auto-memory (write a memory file using the memory system's frontmatter format)
- If a finding could go to multiple files, prefer the most specific target (skill > agent > memory > CLAUDE.md)
- Voice samples always go to voice-profile.md regardless of other routing

### Memory routing specifics

When routing to auto-memory (`~/.claude/projects/*/memory/`), classify the finding:

| Finding type | Memory type | Example |
|-------------|-------------|---------|
| User role or expertise | `user` | "I'm a data scientist" |
| Correction or preference | `feedback` | "don't mock the database" |
| Project fact or decision | `project` | "merge freeze starts Thursday" |
| External resource pointer | `reference` | "bugs tracked in Linear project INGEST" |

Write memory files using the standard frontmatter format:
```markdown
---
name: {descriptive name}
description: {one-line description}
type: {user|feedback|project|reference}
---
{content with Why: and How to apply: lines for feedback/project types}
```

Update MEMORY.md index with a one-line pointer to the new file.

---

## Step 5: Generate Proposed Updates

For each target file, generate updates in three categories:

### ADD — new rules, patterns, examples
Write the rule as it should appear in the file. Concise, actionable, in the file's existing style.

### MODIFY — existing rules that need refinement
Quote the existing text and show what it should become.

### REMOVE — rules that session feedback contradicted
Quote the existing rule and explain why it should go.

### Writing rules for updates

- Match the target file's existing style and structure
- Rules should be imperative: "Always X", "Never Y", "Use X when Y"
- Include a compressed evidence note — not the full quote, just enough to remember why
- **Distill, don't dump.** No transcript text, no verbatim quotes from the session in the rule itself. Evidence is a compressed note; the rule is a fact. If you can't reduce a finding to one imperative sentence + one evidence line, it's not ready to be a rule.
- Don't add rules that duplicate existing ones — check first
- Don't add rules that contradict existing ones without flagging the conflict

### Evidence format

Every proposed update must include the user's actual words:

```
Evidence: "the gradient text is unreadable on dark mode"
```

This lets the user verify the interpretation is correct.

---

## Step 6: Present the Update Plan

Group by file. Show counts. Include evidence. Mark whether each finding came from the audit (proactive) or from explicit user feedback (reactive).

### Format

```
## /levelup report

### [N] updates found across [M] files
### Sources: [X] from audit, [Y] from user feedback

#### ~/.claude/skills/ui/SKILL.md (3 updates)
1. [AUDIT] ADD: "Always set z-index on SVG elements placed over backdrop overlays"
   Evidence: Claude placed SVG behind overlay, user had to ask for fix
2. [FEEDBACK] ADD: "Never use gradient text on dark backgrounds"
   Evidence: "the gradient text is unreadable on dark mode"
3. [AUDIT] MODIFY: color contrast section — add dark mode check requirement
   Evidence: rule existed for light mode but missed dark mode case this session

#### /Users/harshkashyap/Documents/Voice_Profile/voice-profile.md (2 updates)
1. ADD new raw sample: "just make it work and push"
2. UPDATE pattern: add "just" as a filler word the user actually uses (don't strip it)

#### ~/.claude/CLAUDE.md (1 update)
1. ADD rule under [relevant section]: "When converting markdown to docx, always use grid tables"
   Evidence: "the tables look like shit in docx"

#### ~/.claude/skills/catalog/SKILL.md (1 update)
1. MODIFY: ICT filter — also check "years of experience" text, not just Job Profile field
   Evidence: "this one says ICT3 but asks for 5+ years, thats not a match"
```

### After presenting

Use `AskUserQuestion` for approval:

```
header: "Apply"
question: "How should I apply these {N} updates?"
options:
  - Apply all — update every file now
  - Let me pick — I'll tell you which to skip
  - Dry run only — don't apply, just save the report
```

If the user picks "Let me pick", present each file group with:

```
header: "{filename}"
question: "Apply these {N} updates to {file}?"
multiSelect: true
options:
  - #{n}: {brief description of update}
  - #{n}: {brief description of update}
```

Wait for approval. Do not apply anything until approved.

---

## Step 7: Auto-Humanize Proposed Updates

Before applying, run every proposed rule/update through a quick humanizer check:

- Scan for AI vocabulary: "crucial", "leverage", "enhance", "foster", "streamline"
- Scan for filler: "It is important to note that", "In order to"
- Scan for sycophantic tone in rule text
- Replace with direct, imperative language matching the target file's existing style

This prevents AI-sounding rules from landing in human-authored files. If /humanizer skill is available, apply its CRITICAL-level patterns to each proposed update.

---

## Step 8: Apply Approved Updates

### Application rules

- **Read the target file first** — always. Never edit blind.
- **Surgical edits only** — use Edit, not Write. Never rewrite entire files.
- **Preserve existing structure** — add rules in the right section, don't reorganize.
- **Match existing formatting** — if the file uses `###` headers, use `###`. If it uses `-` bullets, use `-`.
- **Voice samples** — append to the Raw Samples section of voice-profile.md. If updating patterns, modify the existing pattern entry.
- **CLAUDE.md rules** — find the right section header. If none fits, add under a new subsection within the most relevant existing section.
- **Skill files** — add rules near related existing rules. If the file has a numbered list, continue the numbering.
- **New files** — if a target file doesn't exist (e.g., a new agent-memory file), create it with minimal structure, then add the update.

### Verification after each edit

After editing a file, re-read the edited section to confirm the edit landed correctly. Don't proceed to the next file until verified.

---

## Step 9: Summary

After all edits are applied:

```
## levelup complete

- [N] updates applied across [M] files
- From audit: [X] (proactive rule improvements)
- From feedback: [Y] (user corrections/preferences)
- Skills improved: /ui, /catalog
- Agents improved: writer, cpp-debugger
- Voice profile: 2 new patterns added
- CLAUDE.md: 1 new rule added

Next session will use these improvements automatically.
```

---

## Edge Cases

### Nothing to update

If the session had no corrections, no feedback, no preferences, AND the audit found no rule violations, missing rules, or stale rules:

```
## /levelup report

No actionable findings in this session.

Inventory: [N] skills checked, [M] agents checked, CLAUDE.md reviewed
Audit: all existing rules held — no violations, gaps, or stale entries
Feedback: no corrections, complaints, or new preferences detected

Nothing to update.
```

Done. Don't fabricate updates. But note: this should be rare if skills/agents were actually used — the audit usually finds something.

### Already ran this session

Track what was proposed by checking if the exact rules already exist in the target files. If all findings map to rules that are already present:

```
## /levelup report

All session learnings already applied. Nothing new to update.
```

### Conflicting feedback

If the user said contradictory things during the session (e.g., "use dark mode" then later "actually use light mode"), use the **latest** statement. Note the conflict in the proposal:

```
1. MODIFY: theme preference — change from "dark mode" to "light mode"
   Evidence: "actually use light mode" (earlier said "use dark mode" — using latest)
```

### Target file doesn't exist

If routing points to a file that doesn't exist yet (e.g., `~/.claude/agent-memory/newagent/MEMORY.md`):

- Create the directory if needed
- Create the file with minimal structure
- Apply the update
- Note in the report: "(file created)"

### User partially approves

If the user says "skip #3" or "apply all except the voice one":

- Apply only approved updates
- Report which were skipped
- Don't re-propose skipped updates if /levelup is run again in the same session

### Ambiguous feedback

If a user message could be feedback or could just be a normal instruction, err on the side of **not** including it. Only include signals where the feedback intent is clear.

---

## What This Skill Does NOT Do

- **No creating new skills** — if feedback implies a new skill is needed, suggest it but don't create one
- **No deleting rules** — only proposes removals, never auto-deletes without the REMOVE being explicitly approved
- **No modifying code files** — only touches config/instruction/profile files
- **No fabricating feedback** — if the session was clean, say so. Don't invent learnings.
- **No full file rewrites** — surgical edits only, always via Edit tool
- **No unsolicited runs** — only runs when the user invokes /levelup
- **No cross-session memory** — mines the current session only. Previous sessions are out of scope.
- **No touching files outside the target set** — only edits skills, agents, voice-profile, CLAUDE.md, and agent-memory. **Never writes to project files** (AGENTS.md, HANDOFF.md, design docs, code, repo root files, etc.) — those are the work product of a session, not durable skill improvements. If a finding is project-specific, surface it in the report and let the user decide; do not auto-write.
- **No updating derived artifacts** — doesn't touch presentation.html, README, or other files that reference skills/agents. Updating slide counts or LinkedIn posts is a separate manual task.

### Anti-list (findings to never propose)

- **The work product itself** (code, drafts, deliverables — they live in the project)
- **Project files** — AGENTS.md, HANDOFF.md, design docs, repo-root READMEs, and any other file inside the user's working directory. /levelup edits skills, agents, voice-profile, CLAUDE.md, and agent-memory only. Project files are the user's territory; surface project-specific findings in the report and let the user decide what to do.
- **The steps taken on a one-off task** (debugging paths, dead ends)
- **Findings already in the target file** — update the existing line in place, never duplicate
- **Options discussed but not decided** — wait for the decision
- **Secrets of any kind** — store the path, never the value
- **Findings that fail the durability test** (Step 2.5) — even if the signal is real, if a fresh session wouldn't behave differently without it, skip it
