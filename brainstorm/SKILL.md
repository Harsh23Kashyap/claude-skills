---
name: brainstorming
description: "You MUST use this before any creative work - creating features, building components, adding functionality, or modifying behavior. Explores user intent, requirements and design before implementation."
---

# Brainstorming Ideas Into Designs

Turn ideas into designs through collaborative dialogue using menu-driven questions.

## Usage

```
/brainstorm                          # start brainstorming (auto-detects scope)
/brainstorm "add dark mode"          # brainstorm a specific topic
/brainstorm --deep "redesign auth"   # full creative diamond: diverge → reframe → stress → converge
/brainstorm help                     # show what this skill does
```

## Help Handler

If the user's input is `help` or `/brainstorm help`, print this and stop:

```
/brainstorm — Idea-to-Design Skill

Explores intent, asks menu-driven questions, proposes approaches, presents
a design for approval, then transitions to implementation.

MODES
  Auto         Detects scope from your request. Quick questions get fast
               answers. Complex features get the full design flow.
  Full         9-step checklist: context, questions, approaches, design,
               spec doc, review, implementation handoff.
  --deep       Creative Diamond: wild ideas → multi-lens reframe →
               devil's advocate stress test → converge on design.

USAGE
  /brainstorm                    Start brainstorming
  /brainstorm "topic"            Brainstorm a specific topic
  /brainstorm --deep "topic"     Full creative divergence before converging
  /brainstorm help               This help text

TRIGGER RULES
  Auto-triggers on: "build", "create", "add feature", "design", "how should we"
  Manual only: /brainstorm or when user explicitly asks to brainstorm
```

---

## Trigger Rules

**Auto-trigger** when the user's message contains creative/design intent:
- "build me a...", "create a...", "add a feature for...", "design a...", "how should we approach..."
- Any request that involves creating new functionality, components, or systems

**Do NOT auto-trigger** for:
- Bug fixes, typo corrections, simple config changes
- Questions about existing code ("what does X do?", "where is Y?")
- Explicit implementation requests with clear specs already provided
- When another skill is more appropriate (e.g., `/ui` for frontend, `/debugger` for logs)

**Manual trigger**: `/brainstorm` always starts the skill regardless of content.

---

## Step 0: Check for Prior Work

Before asking any questions, check if this topic has been brainstormed before:

```
Search for:
- .claude/brainstorm-history.md (check for entries matching the topic)
- Existing spec/design docs in the project (grep for the topic in docs/, specs/, plans/)
- Recent commits mentioning the topic (git log --oneline -20 --grep="topic")
- Notes or approach docs (.claude/thoughts/, approach_notes/)
```

**If a match exists in brainstorm-history.md**, load the previous decisions and present them:
> "This topic was brainstormed on [date]. Previous decisions: [summary]. Want to continue from there, revisit, or start fresh?"

Use `AskUserQuestion` for this:
```
header: "Prior work"
options:
  - Continue — build on previous decisions
  - Revisit — re-evaluate with fresh eyes
  - Start fresh — ignore previous work entirely
```

If continuing, skip questions that were already answered and jump to the next unresolved decision point.

---

<HARD-GATE>
Do NOT write code, scaffold projects, or take implementation actions until you have presented a design and the user has approved it.
</HARD-GATE>

## Process

### 1. Explore Context

Check the current project state: files, structure, recent commits, existing patterns. Understand what you're working with before asking questions.

### 2. Ask Clarifying Questions (Menu-Driven)

**ALWAYS use the `AskUserQuestion` tool** for questions. Never ask questions as plain text when multiple choice is possible. This gives the user clickable UI chips instead of having to type answers.

**Rules:**
- One `AskUserQuestion` call per turn (1-4 questions max per call)
- Every option MUST have a `description` field explaining what it means
- Use `multiSelect: true` when choices aren't mutually exclusive
- Add `(Recommended)` to the end of the best option's label
- Keep `header` to 12 characters max
- 2-4 options per question (the user can always pick "Other" to type freely). Default to **3** — it's the sweet spot. If you find yourself at 4, drop the weakest option. Long option lists trigger "None" or "Other stuff don't like any" responses; narrow first.

**Question sequencing:**
1. **Purpose & scope** — what are we building and why?
2. **Constraints** — technical requirements, timeline, dependencies?
3. **Success criteria** — how do we know it's done?
4. **Edge cases** — what happens when things go wrong?

Only ask questions where the answer isn't obvious from context. If the project README explains the tech stack, don't ask "what framework?"

### 3. Propose 2-3 Approaches

Present options using `AskUserQuestion`:

```
header: "Approach"
question: "Which approach should we take?"
options:
  - Option A (Recommended) — brief description of trade-offs
  - Option B — brief description of trade-offs
  - Option C — brief description of trade-offs
```

Lead with your recommendation. Explain WHY it's recommended in the description.

### 4. Present Design

Once you understand what to build, present the design section by section. Scale each section to its complexity — a few sentences if straightforward, up to 200-300 words if nuanced.

**Cover:** architecture, components, data flow, error handling, testing approach.

After each section, ask:

```
header: "Design check"
question: "Does this section look right?"
options:
  - Looks good, continue — move to next section
  - Needs changes — I'll explain what to adjust
```

### 5. Design Approval

After presenting all sections:

```
header: "Approval"
question: "Design complete. How should we proceed?"
options:
  - Approved, start implementing — proceed to code
  - Save as spec doc first — write design to a file before implementing
  - Needs more detail — expand specific sections
  - Start over — rethink the approach
```

### 6. Spec Document (If Requested)

If the user chose "Save as spec doc":

```
header: "Spec location"
question: "Where should I save the design spec?"
options:
  - Current directory — ./design-{topic}.md
  - Project docs — ./docs/design-{topic}.md
  - Custom path — I'll specify
```

Write the spec, commit it, then proceed to implementation.

### 7. Transition to Implementation

Hand off to the appropriate next step. Do NOT assume a specific skill exists — use whatever implementation approach fits the project:
- For code changes: proceed to plan mode or direct implementation
- For UI work: invoke `/ui` if appropriate
- For complex multi-step work: create a task list and work through it

---

## Key Principles

- **AskUserQuestion is mandatory** — never ask questions as plain text when options exist
- **One question at a time** — don't overwhelm with 10 questions in one message
- **YAGNI ruthlessly** — cut unnecessary features from designs
- **Incremental validation** — present design in sections, get approval before moving on
- **Expand, don't restart** — "more detail" means expand in place, not re-run questions
- **Honor interrupts** — if user says "just build it", skip the ceremony and implement

## Design Quality

- Break systems into small units with clear purposes and interfaces
- Each unit should be understandable without reading its internals
- Prefer smaller files over monolithic ones
- Follow existing patterns in the codebase — don't invent new conventions
- Where existing code has problems that affect the work, fix them as part of the design

## Visual Companion

When upcoming questions involve visual content (mockups, layouts, diagrams), offer the browser companion:

> "Some of what we're working on might be easier to show visually in a browser. Want me to generate mockups and diagrams as we go? (Opens a local HTML file)"

**This offer is its own message** — don't combine with other questions.

**Decision per question:** even after accepting, only use browser for genuinely visual content (mockups, wireframes, layout comparisons). Use terminal for text content (requirements, tradeoffs, scope decisions).

If they agree, generate self-contained HTML files using the `/ui` skill's design system. No external dependencies.

---

## Post-Brainstorm: Learning & History

After EVERY brainstorm that reaches the implementation phase (approved design), do these two things:

### 1. Append to Brainstorm History

Write a concise entry to `.claude/brainstorm-history.md` (create if it doesn't exist):

```markdown
## [Topic Name] — [Date]

**Decisions:**
- [Key decision 1]
- [Key decision 2]

**Approach chosen:** [Brief description]
**Outcome:** [Implemented / Deferred / Partially done]
**Files affected:** [list]
```

Keep entries under 10 lines. This is a lookup index, not documentation.

### 2. Extract Reusable Preferences

After each brainstorm, silently evaluate: did the user express a preference that would apply to FUTURE brainstorms? Examples:
- "I always want the simple approach"
- Repeatedly choosing the same option category (e.g., always picks "minimal" over "full-featured")
- Tech stack preferences ("use execCommand, not a library")
- Design style preferences ("frosted glass light theme, not dark")

If yes, save to auto-memory using the standard memory format:
```
type: feedback
description: brainstorm preference — [what it is]
content: [the preference + why + how to apply]
```

**Do NOT ask the user about this.** Silently observe and save. The `/levelup` skill can refine these later.

---

## Speed Modes

The skill should adapt its depth to the request complexity:

| Signal | Behavior |
|--------|----------|
| User provides detailed specs with their request | Skip questions, go straight to approach proposal |
| Topic matches a previous brainstorm-history entry | Load context, ask only "continue or revisit?" |
| User says "quick", "just do it", "skip questions" | 1 question max, then propose and implement |
| Open-ended request with no clear direction | Full flow (questions → approaches → design → approval) |

**Never force the full ceremony on a user who clearly knows what they want.**

---

## Deep Mode: Creative Diamond (--deep)

When `--deep` flag is used, run a 4-phase divergent-convergent process before the standard design flow. This replaces Step 2 (clarifying questions) and Step 3 (propose approaches) with a richer creative process.

### Phase 1: Diverge (Wild Ideas)

Generate 5-8 ideas ranging from conventional to deliberately unconventional. No filtering, no judgment. Include ideas that seem impractical — they often contain useful seeds.

**Idea generation heuristics:**
1. The obvious/conventional approach
2. A variation on conventional
3. Do the exact opposite
4. What if this were 10x simpler?
5. What if this were 10x more powerful?
6. Steal a pattern from a completely different domain
7. What if we didn't build this at all? (solve the underlying problem differently)
8. The weird one nobody would suggest in a meeting

Present as a numbered dump, then ask:
```
header: "Shortlist"
question: "Which 2-3 ideas intrigue you most? (Pick by number)"
options:
  - I'll pick specific numbers — let me choose
  - Top 3 look good — take the first three conventional ones
  - Generate more — these don't excite me yet
  - Skip to #7 or #8 — I want the unconventional path
```

### Phase 2: Reframe (Multi-Lens)

Take the shortlisted ideas and examine each from 4 angles. Present as a compact table per idea:

| Lens | Question | Finding |
|------|----------|---------|
| **User** | Who benefits? What's their experience? | [specific answer] |
| **Technical** | What's the cost, complexity, risk? | [specific answer] |
| **Constraint** | What are we NOT allowed to do? What's fixed? | [specific answer] |
| **Inversion** | What if we did the opposite? | [specific answer] |

After presenting, ask:
```
header: "Direction"
question: "Which idea + lens combination feels strongest?"
options:
  - Idea [N] looks best — develop this one
  - Combine [N] and [M] — merge the best parts
  - The inversion angle on [N] — flip it and explore that
  - None of these — reframe differently
```

### Phase 3: Stress Test (Devil's Advocate)

For the leading idea, actively attack it with 4 questions:

1. **"What would make this fail?"** — identify the single biggest risk
2. **"Who would hate this?"** — find the stakeholder or user who'd push back
3. **"What's the laziest version that still works?"** — find the MVP inside the idea
4. **"What happens in 6 months?"** — does this create technical debt or lock-in?

Present findings bluntly. Then ask:
```
header: "Proceed"
question: "Given these risks, how should we move forward?"
options:
  - Accept the risks, proceed — the strengths outweigh concerns
  - Mitigate — address specific risks in the design
  - Pivot to the lazy version — build the MVP the stress test revealed
  - Go back to Phase 1 — we need different ideas entirely
```

### Phase 4: Converge

Now enter the standard design flow (Step 4 onward):
- Present the design section by section
- Get incremental approval
- Transition to implementation

The key difference: by this point, the design is informed by wild divergence, multiple perspectives, and active stress testing — not just the first reasonable idea that came to mind.

### When to Suggest --deep

Even when the user didn't use `--deep`, suggest it when:
- The topic is genuinely ambiguous (no clear "right answer")
- The user says "I'm not sure what I want" or "explore options"
- The request could be solved 5+ completely different ways
- Previous brainstorm-history shows the user revisited this topic (sign the first approach wasn't right)



