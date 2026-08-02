# Introduction

**Goal:** Convince the reviewer that the problem matters and that your solution is plausible and supported.

## Paragraph roles (one paragraph ≈ one role)

1. **Problem definition** — What is the task, setting, or failure mode? Why care?
2. **Limitations of existing work** — What do prior methods not handle well? Be specific.
3. **Core idea** — What is your single main idea (mechanism-level, not branding)?
4. **Evidence (key results)** — Preview the strongest quantitative findings (with numbers).
5. **Contributions** — Numbered list: each item is a *claim* the paper will substantiate later.

## Rules

- Do not introduce unrelated themes; every paragraph should chain problem → gap → idea → evidence.
- Contributions must be falsifiable: a reviewer can check each against Method + Experiments.
- After drafting, map each contribution to sections/tables/figures that support it.

## Claim–evidence (mandatory here)

For every sentence that states novelty, gain, or generality: label supported / weak / missing and fix before proceeding.

## Common failures

- “Related work in prose” instead of positioning toward your gap.
- Contributions that repeat the abstract without adding precision.
- Promising “efficiency” or “robustness” without defining metrics.

## Systems / multi-agent papers

- Contribution bullets should include **architectural** and **algorithmic** claims separately when both exist.
- Preview one offline metric in paragraph 4 if available (e.g., nDCG@5 with baseline name).
