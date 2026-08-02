# LaTeX Integration (with latex-document skill)

**Goal:** Keep writing quality (this skill) and build quality (latex-document skill) aligned.

## When to load both skills

- Drafting or rewriting `.tex` sections
- Fixing compile errors, overfull boxes, figure placement
- Syncing tables from CSV/JSON evaluation exports
- Submission rebuild (PDF + portal artifacts)

## Recommended workflow

1. **Story block** (research-paper-writing) — problem, gap, idea, evidence list.
2. **Outline** — section bullets before touching `.tex`.
3. **Draft in `.tex`** — one section at a time; paragraph rules apply to prose inside `\section{}`.
4. **Preflight** — `latex_lint.sh`, `latex_citation_extract.sh --check`, `rg '\\todo'`.
5. **Compile** — `compile_latex.sh main.tex --use-latexmk --preview`.
6. **Reverse outline** — from PDF or `.tex` topic sentences; fix drift.
7. **Claim–evidence map** — abstract numbers ↔ tables.

## Tables from evaluation exports

```bash
cd ~/latex-document-skill
python3 scripts/csv_to_latex.py path/to/table2_ablation.csv \
  --style booktabs --caption "Ablation study" --label tab:ablation
```

Paste into `sections/` or `tables/`; do not hand-type numbers that exist in CSV.

## Figures

- Architecture: prefer TikZ/Draw.io source under `figures/source/`; export PDF for `\includegraphics`.
- Pipeline figures: match agent names in caption to Section 3 text exactly.

## Common LaTeX writing mistakes (reviewer-visible)

- `\textbf{}` overload in related work.
- Floats far from first reference — use `[htbp]` or rewrite reference order.
- `\cite{}` inside abstract (forbidden in most venues).
- Undefined acronyms on first use.
- `\todo{}` left in submission PDF.

## Multi-file projects

- Single entry: `main.tex` with `\input{sections/...}`.
- Label namespace: `fig:`, `tab:`, `sec:` prefixes consistently.
- Build from manuscript root, not individual section files.
