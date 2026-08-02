# Journal & Long-Form Venue Guide

**Goal:** Adapt conference-style drafts to journal expectations (JAAMAS, TIST, JAIR, etc.) without padding or scope creep.

## How journals differ from conferences

| Dimension | Conference habit | Journal expectation |
|-----------|------------------|---------------------|
| Length | Tight 8–10 pp | Allow depth; cut repetition not substance |
| Related work | Short | Thematic, comparative, gap-forward |
| Evaluation | One strong table | Main results + ablations + fairness/limitations |
| Reproducibility | Appendix optional | Artifacts, setup, hyperparameters expected |
| Impact | Future work one line | Broader impact / limitations substantive |

## Structure checklist (7-section model)

1. Introduction — problem, gap, idea, preview results, contributions
2. Background / Related work — themes, not paper lists
3. System / Architecture — boundaries, figure, agent roles
4. Method / Matching — mechanism, signals, algorithm
5. Evaluation — setup, baselines, ablations, significance, fairness
6. Discussion — limitations, threats to validity, deployment notes
7. Conclusion — recap only; no new claims

## Submission hygiene

- Resolve all `\todo{}` and placeholder author blocks before upload.
- Citation audit: every `\cite{}` key exists in `.bib`; no orphan `\todo{Cite …}`.
- Figure/table list matches text references (`\ref{fig:…}`, `\ref{tab:…}`).
- Abstract numbers must match Table 1 (or designated main table).
- Build script documented (`build_all.sh`, `latexmk`, or `compile_latex.sh`).

## Professor / QA pass (before resubmit)

- [ ] Contribution sentence appears in abstract, intro, and conclusion (same wording).
- [ ] “Engine” vs “agent” terminology consistent globally.
- [ ] Every contribution bullet maps to a section + table/figure.
- [ ] No unsupported “significantly” without test or CI.
- [ ] Limitations section exists and matches evaluated scope.

## Integration with LaTeX skill

- Multi-file manuscripts: compile from root `main.tex` with `--use-latexmk`.
- Count TODOs: `rg '\\todo' manuscript/`
- Citation check: `bash ~/latex-document-skill/scripts/latex_citation_extract.sh main.tex --check`
- Diff after rewrite: `bash ~/latex-document-skill/scripts/latex_diff.sh old.tex new.tex --compile`
