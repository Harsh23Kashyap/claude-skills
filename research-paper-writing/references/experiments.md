# Experiments

**Goal:** Provide evidence that matches the claims in Abstract, Introduction, and Method.

## Required components

1. **Setup** — Datasets, splits, metrics, baselines, implementation details (reproducibility).
2. **Main results** — Primary tables/figures vs **strong** baselines; statistical reporting if standard for venue.
3. **Ablations** — Each important module/loss/hyperpolicy tied to a claim.
4. **Analysis** — Qualitative or diagnostic support for *why* gains happen (not only that they happen).
5. **Limitations** — Where the method fails or scope ends (builds trust).

## Rules

- Numbers in text must appear in tables/figures or appendix; no “ghost” results.
- Compare against the strongest reasonable baselines for the claim (not only weak defaults).
- Every row/column in a table should answer a question the reviewer will ask.

## Claim coverage matrix

Before finalizing, list each main claim and point to the experiment that tests it.

## Common failures

- Missing ablation for the central mechanism.
- Metric cherry-picking (only reporting favorable subsets).
- Vague “we observe better performance” without table reference and magnitude.
