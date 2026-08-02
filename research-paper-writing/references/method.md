# Method

**Goal:** Explain how the approach works so a knowledgeable reader could reimplement the core idea.

## Per-subsection template

Every subsection (or paragraph group) should cover:

1. **Motivation** — Why this component exists (failure mode or objective it addresses).
2. **Design** — Precise description: inputs, outputs, operations, losses, inductive biases.
3. **Advantage** — Why this design helps relative to alternatives (can point forward to ablations).

## Presentation rules

- Prefer **mechanism-first** narrative: intuition, then formalism, not the reverse unless standard in the venue.
- Avoid orphan modules: if you show a block in a figure, the text must say *why* it is there.
- Notation: define symbols once; reuse consistently; figure captions should match notation.

## Soundness hooks

- State assumptions explicitly (data, architecture class, optimization, inference).
- If a choice is unusual, justify with goal + tradeoff, or cite + adapt.

## Common failures

- Architecture diagram with no training objective linkage.
- “We use a standard transformer” with no task-specific interface described.
- Mixing preliminaries with novelty so the reader cannot find the core idea.
