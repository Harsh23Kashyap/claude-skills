# Abstract

**Goal:** Summarize the full paper clearly and precisely in one pass.

## Structure (use in order)

1. **Problem** — What task or limitation motivates the work?
2. **Gap** — What is missing in prior approaches (one sharp sentence)?
3. **Method** — What does your approach do at a high level?
4. **Mechanism** — What is the core technical idea (not a list of modules)?
5. **Results** — Main quantitative outcomes (numbers, datasets, metrics as space allows).
6. **Impact** — Why the results matter (one sentence; no hype without numbers).

## Constraints

- No citations.
- No vague superlatives; every strong adjective needs a number or a defined comparison.
- Include at least one concrete quantitative result if the paper reports any.

## Common failures to avoid

- Burying the mechanism in generic “we propose a novel framework” language.
- Abstract that reads like an introduction (long motivation, no result).
- Claiming “state of the art” without naming metric, dataset, and margin.

## Multi-agent / systems papers

- Name agents consistently with architecture figure (see `architecture-systems.md`).
- Abstract should state *what is modular* and *what improved* (metric + delta), not only “we present a platform”.

## After drafting

- Run claim–evidence check: each sentence in the abstract must be supported in the paper body.
- Ensure terminology matches the rest of the paper exactly.
