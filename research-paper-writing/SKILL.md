---
name: research-paper-writing
description: Advanced system for writing, rewriting, and reviewing ML/CV/NLP and multi-agent systems research papers with strict clarity, logical flow, and claim–evidence alignment. Use for conference and journal submissions; pairs with the latex-document skill for .tex build and table sync.
disable-model-invocation: true
---

# Research Paper Writing (Full System)

> **Last updated:** 2026-05-28 · **Companion skill:** `latex-document` (compile, lint, CSV tables, latexdiff)

---

## Help

| Command | Action |
|---------|--------|
| `/research-paper-writing` | Full workflow (default) |
| Story first | Define paper story block before any prose |
| Section guide | Load one file from `references/` only when needed |

---

## Overview

Transform a draft into a **reviewer-optimized, high-clarity submission**.

Priorities:

- First impression (Abstract + Figure 1 + main table)
- Argument flow (problem → gap → idea → evidence)
- Claim–evidence alignment (no ghost numbers)
- One paragraph = one idea
- Minimal reviewer friction

---

## Core Workflow (strict order)

### 1. Paper story (mandatory)

```
Problem:
Why it matters:
Gap in existing work:
Core idea:
Key mechanism:
Why it works:
Evidence available:
```

If any field is unclear → **stop**. Do not draft prose.

### 2. Section outline

Per section: goal + 3–7 bullets + logical order. Reject sections that do not support the story.

### 3. Paragraph-by-paragraph writing

- One paragraph = one message
- First sentence = paragraph purpose
- Sentences connect via cause, contrast, consequence, refinement, or example

### 4. Reverse outlining (after each section)

Extract section thesis + paragraph topic sentences. Map topic → thesis and evidence → topic. Rewrite if mapping fails.

### 5. Claim–evidence verification

Mandatory for Abstract and Introduction. Label each claim: **supported / weak / missing**. Fix before continuing.

### 6. Adversarial review

Harsh reviewer pass: unclear? unsupported? incremental? confusing? Fix must-fix items.

---

## Section guides (load on demand)

| Section | File |
|---------|------|
| Abstract | `references/abstract.md` |
| Introduction | `references/introduction.md` |
| Related work | `references/related-work.md` |
| Method | `references/method.md` |
| Architecture / multi-agent | `references/architecture-systems.md` |
| Experiments | `references/experiments.md` |
| Conclusion | `references/conclusion.md` |
| Self-review | `references/paper-review.md` |
| Paragraph clarity | `references/paragraph-clarity.md` |
| Journal / long-form | `references/journal-venue.md` |
| LaTeX build & tables | `references/latex-integration.md` |

Do **not** load all guides at once.

---

## Global principles

1. **One paragraph = one idea** — clear topic sentence, coherent middle, purposeful end.
2. **Explicit first sentence** — reader knows what the paragraph does immediately.
3. **Self-contained terms** — define before reuse; no context-only jargon.
4. **Logical flow** — every sentence relates to the previous.
5. **Terminology consistency** — one concept, one name (e.g., Matchmaking Agent, not “engine”).
6. **No empty claims** — no “significantly”, “robust”, “efficient” without numbers or defined comparisons.
7. **Visuals = content** — figures/tables must stand alone and match abstract claims.

---

## Figures and tables

- **Figure 1 (teaser):** problem → method → outcome; understandable without body text.
- **Pipeline / architecture:** minimal text; labeled arrows; names match Method section.
- **Tables:** booktabs-style clarity; highlight key cells; every row answers a reviewer question.

---

## No hallucination constraint

When editing existing work:

- Do **not** add results, experiments, or numbers not in source artifacts
- Do **not** invent citations

Allowed: rewrite, reorder, clarify, downgrade claims, remove unsupported content.

---

## Output contract

When rewriting or drafting, deliver in this order:

### 1. Section outline

3–7 bullets with explicit role per bullet.

### 2. Paragraphs (one at a time)

Each paragraph labeled with:

- **Role:** opening | gap | method | evidence | transition | limitation
- **Topic sentence** (draft text)
- **Evidence pointer:** table/figure/section (if applicable)

### 3. Self-review checklist

- [ ] Clarity (one idea per paragraph)
- [ ] Flow (sentence-to-sentence links)
- [ ] Terminology consistent
- [ ] No unsupported claims
- [ ] Abstract numbers match main table

### 4. Claim–evidence map

| Claim | Location (sec/fig/tab) | Status |
|-------|------------------------|--------|
| … | … | supported / weak / missing |

---

## Execution rules

1. Build outline before writing prose.
2. Write **one paragraph at a time**; run `paragraph-clarity.md` check after each section.
3. Maintain terminology consistency globally (one concept → one name).
4. Remove or downgrade unsupported claims.
5. Prefer clarity over sophistication.
6. Load **one** section guide at a time.
7. Run adversarial review (`paper-review.md`) before submission.

---

## Skill sync (maintenance)

| Copy | Path |
|------|------|
| Cursor | `~/.cursor/skills/research-paper-writing/` |
| Claude Code | `~/.claude/skills/research-paper-writing/` |
| Codex | `~/.codex/skills/research-paper-writing/` |

When updating, sync all three roots: `SKILL.md` + entire `references/` folder.

**Last updated:** 2026-05-28

---

## Final principle

A strong paper is **easy to read and hard to reject**. If a tired reviewer must re-read a paragraph, rewrite it.
