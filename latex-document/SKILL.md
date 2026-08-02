---
name: latex-document
description: >
  Creates, compiles, and converts LaTeX documents to professional PDF with PNG previews
  using the latex-document-skill repo (scripts, templates, references). Covers resumes
  (ATS-safe variants), cover letters, invoices, reports, academic papers, theses,
  academic CVs, Beamer decks, tikzposter posters, exams, books, cheat sheets, homework,
  lab reports, lecture notes, fillable forms, conditional documents, mail merge from
  CSV/JSON, latexdiff, matplotlib/pgfplots charts, CSV-to-booktabs tables,
  Mermaid/Graphviz/PlantUML, Pandoc conversion, PDF merge/encrypt/optimize/extract,
  pdf-to-images, form fill (fillable and annotation), BibTeX fetch from DOI/arXiv,
  lint/wordcount/analysis/package checks, and PDF-to-LaTeX reconstruction with profiles
  (math, business, legal, general). Compilation uses pdflatex/xelatex/lualatex
  auto-detection, optional latexmk, direct pdflatex fallback, PDF/A, texfot filtering,
  log review, page-count checks, and PDF text/layout review. Use when the user works
  with this repository, LaTeX, .tex compilation, templates under assets/templates,
  multi-file journal submissions, manuscript/PDF cleanup, figure/table placement,
  appendices or supplementary information, or the bundled scripts under scripts/.
---

# LaTeX document skill

## Where this skill lives (read this first)

| Item | Path |
|------|------|
| **Cursor** | `~/.cursor/skills/latex-document/SKILL.md` |
| **Claude Code** | `~/.claude/skills/latex-document/SKILL.md` |
| **Codex** | `~/.codex/skills/latex-document/SKILL.md` |
| **Bundled repo** (scripts, templates, references) | `~/latex-document-skill` |

Cursor discovers **personal** skills under `~/.cursor/skills/<name>/SKILL.md`. A copy nested at `~/latex-document-skill/.cursor/skills/` only applies when that folder is opened as the project root.

**Always** `cd ~/latex-document-skill` before running script examples (or pass absolute paths under that directory).

One-time setup: `pip install -r ~/latex-document-skill/requirements.txt` and `bash ~/latex-document-skill/setup.sh`.

Markdown links below resolve from this skill file into `~/latex-document-skill/` (via relative paths).

Upstream spec: [SKILL.md](../../../latex-document-skill/SKILL.md).

---

## Quick start

```bash
cd ~/latex-document-skill
bash setup.sh              # or: bash setup.sh --check
bash scripts/compile_latex.sh path/to/doc.tex --preview --preview-dir ./outputs
```

Templates live in `assets/templates/`. The root [SKILL.md](../../../latex-document-skill/SKILL.md) is the longest single reference; this file is the **operational** guide for Cursor.

---

## Create documents (expanded workflow)

1. **Classify** the deliverable (resume, thesis, poster, cheat sheet, form, etc.).
2. **Poster:** read [poster-design-guide.md](../../../latex-document-skill/references/poster-design-guide.md). Choose `poster.tex` (portrait A0) or `poster-landscape.tex`. Confirm conference preset (NeurIPS/ICML/CVPR/ICLR sizing), orientation, layout archetype (traditional / BetterPoster / visual-heavy), and palette.
3. **Cheat sheet:** read [cheatsheet-guide.md](../../../latex-document-skill/references/cheatsheet-guide.md). Pick:
   - `cheatsheet.tex` — 3-column landscape, 7pt, general reference
   - `cheatsheet-exam.tex` — 2-column portrait, 6pt, exam formula sheet
   - `cheatsheet-code.tex` — 4-column landscape, code/minted emphasis
4. **Enrichment (ask when useful):** charts (pgfplots or `generate_chart.py`), TikZ or Mermaid flowcharts, bibliography, `csv_to_latex.py` tables, watermarks, subfigures, landscape sections. Skip for simple letters/invoices if the user already specified content.
5. **Assets:**
   - Matplotlib: `python3 scripts/generate_chart.py bar --data '{"x":["A","B"],"y":[1,2]}' --output fig.png` (types: `bar`, `line`, `scatter`, `pie`, `heatmap`, `box`, `histogram`, `area`, `radar`; run `--help`).
   - Mermaid: `bash scripts/mermaid_to_image.sh diagram.mmd output.png`
   - Graphviz: `bash scripts/graphviz_to_pdf.sh diagram.dot output.pdf`
   - PlantUML: `bash scripts/plantuml_to_pdf.sh diagram.puml output.pdf`
6. **Long documents (about 5+ pages):** read [long-form-best-practices.md](../../../latex-document-skill/references/long-form-best-practices.md) first. Prefer prose over bullet walls, compact lists once globally, vary section patterns, limit `\newpage`, size figures ~0.75–0.85 `\textwidth`, fix `<`/`>` in text mode.
7. **Optional preflight:** `bash scripts/latex_package_check.sh doc.tex` (add `--install` if allowed). Lint: `bash scripts/latex_lint.sh doc.tex`.
8. **Compile** with `compile_latex.sh` (below). With `--preview`, open PNGs to verify layout.

---

## Compilation (`compile_latex.sh`)

### Common invocations

```bash
bash scripts/compile_latex.sh doc.tex
bash scripts/compile_latex.sh doc.tex --preview --preview-dir ./outputs
bash scripts/compile_latex.sh doc.tex --use-latexmk --preview --preview-dir ./outputs
bash scripts/compile_latex.sh doc.tex --engine xelatex
bash scripts/compile_latex.sh doc.tex --engine lualatex
bash scripts/compile_latex.sh doc.tex --pdfa
bash scripts/compile_latex.sh doc.tex --auto-fix --preview --preview-dir ./outputs
bash scripts/compile_latex.sh doc.tex --verbose
bash scripts/compile_latex.sh doc.tex --quiet
bash scripts/compile_latex.sh doc.tex --clean
```

### Flag reference

| Flag | Purpose |
|------|---------|
| `--preview` | After PDF, emit PNGs via `pdftoppm` |
| `--preview-dir DIR` | PNG output directory (default: beside `.tex`) |
| `--engine` | `pdflatex` (default), `xelatex`, or `lualatex` |
| `--use-latexmk` | `latexmk` backend for bib/index/glossary-aware multi-pass |
| `--pdfa` | PDF/A-2b (injects `pdfx`) |
| `--auto-fix` | Temp copy: add `[htbp]` to naked `figure`/`table`; may inject `microtype` if overfull boxes |
| `--verbose` | Full engine log |
| `--quiet` | Errors only |
| `--clean` | Delete aux files (`.aux`, `.log`, `.bbl`, `.fdb_latexmk`, …), no compile |

### Engine and bibliography detection

- **XeLaTeX** if the document uses `fontspec`, `xeCJK`, or `polyglossia`.
- **LuaLaTeX** if it uses `luacode` or `luatextra`.
- Otherwise **pdfLaTeX**.
- **bibtex** when the source has `\bibliography{...}`; **biber** when it has `\addbibresource{...}`.
- **makeindex** / **makeglossaries** run when those commands appear.

### Runtime behavior (expectations)

- Uses `-interaction=nonstopmode` so PDFs can be produced despite warnings that clear on later passes.
- If TeX is missing, the script may **trigger installs** — do **not** run many compiles in parallel on first install (package manager lock). Prefer `setup.sh` once, then compile.
- If `texfot` is available, default output is filtered; use `--verbose` for raw logs.

---

## Tables from CSV (`csv_to_latex.py`)

```bash
python3 scripts/csv_to_latex.py data.csv --style booktabs --alternating-rows \
  --caption "Results" --label tab:results --max-rows 50
```

Styles include `booktabs`, `grid`, `simple`, `plain`. Escapes LaTeX specials; aligns numeric columns. Details: run `--help` and see [tables-and-images.md](../../../latex-document-skill/references/tables-and-images.md).

---

## Mail merge (`mail_merge.py`)

Generate many PDFs from one `.tex` + CSV/JSON/JSONL.

```bash
python3 scripts/mail_merge.py assets/templates/mail-merge-letter.tex contacts.csv \
  --output-dir ./letters --workers 4 --merge --merge-name all_letters.pdf
```

- **Simple placeholders:** `{{field_name}}` in the template (LaTeX special chars escaped).
- **Jinja2:** pass `--jinja2` with `<< var >>` / `<% if %>` (see [interactive-features.md](../../../latex-document-skill/references/interactive-features.md)).
- Example letter shell: `assets/templates/mail-merge-letter.tex`.

---

## Version diff (`latex_diff.sh`)

```bash
bash scripts/latex_diff.sh old.tex new.tex --compile --preview
bash scripts/latex_diff.sh paper.tex --git-rev HEAD~3 --compile
bash scripts/latex_diff.sh old/main.tex new/main.tex --flatten --compile
```

Markup styles (`--type`): `UNDERLINE`, `CTRADITIONAL`, `CFONT`, `CHANGEBAR`, `CCHANGEBAR`, `CULINECHBAR`, `FONTSTRIKE`, `INVISIBLE`. Full options: [interactive-features.md](../../../latex-document-skill/references/interactive-features.md).

---

## Pandoc conversion (`convert_document.sh`)

```bash
bash scripts/convert_document.sh notes.md notes.tex --standalone --toc
bash scripts/convert_document.sh manuscript.docx out.tex --bibliography refs.bib --csl ieee.csl
bash scripts/convert_document.sh paper.tex paper.pdf
```

See [format-conversion.md](../../../latex-document-skill/references/format-conversion.md).

---

## PDF → LaTeX reconstruction

1. Read [pdf-conversion.md](../../../latex-document-skill/references/pdf-conversion.md).
2. Rasterize: `bash scripts/pdf_to_images.sh input.pdf ./tmp/pages --dpi 200 --max-dim 2000`
3. Pick a **profile** under `references/profiles/`: `math-notes.md`, `business-document.md`, `legal-document.md`, `general-notes.md`.
4. OCR / vision pass per page or batch; build shared preamble; stitch `.tex` chunks.
5. Validate: `python3 scripts/validate_latex.py …` (see script `--help`).
6. Compile with `compile_latex.sh`.

**Scaling:** ~1–10 pages → one batch; 11–20 → split; 21+ → about **7 pages per parallel batch** to keep error rates low.

---

## PDF forms and annotations

**1) Detect**

```bash
python3 scripts/pdf_check_form.py form.pdf
```

**2a) Fillable form**

```bash
python3 scripts/pdf_extract_fields.py form.pdf field_info.json
# Build field_values.json, then:
python3 scripts/pdf_fill_form.py form.pdf field_values.json out.pdf
```

**2b) Non-fillable (flat) form**

```bash
bash scripts/pdf_to_images.sh form.pdf ./tmp/pages
# Build fields.json with bounding boxes per field; validate:
python3 scripts/pdf_validate_boxes.py fields.json --image ./tmp/pages/page-001.png --output validation.png --page 1
python3 scripts/pdf_fill_annotations.py form.pdf fields.json out.pdf
```

Field JSON schemas and advanced ops: [pdf-operations.md](../../../latex-document-skill/references/pdf-operations.md).

---

## PDF utilities (qpdf-based)

| Task | Script |
|------|--------|
| Merge | `bash scripts/pdf_merge.sh a.pdf b.pdf --output out.pdf` |
| Encrypt | `bash scripts/pdf_encrypt.sh doc.pdf --user-password '…'` — **ask user for password**; see [script-tools.md](../../../latex-document-skill/references/script-tools.md) |
| Optimize | `bash scripts/pdf_optimize.sh big.pdf --output small.pdf` |
| Extract pages | `bash scripts/pdf_extract_pages.sh in.pdf --pages 1-10 --output part.pdf` |

---

## Bibliography fetch (`fetch_bibtex.sh`)

```bash
bash scripts/fetch_bibtex.sh 10.1038/nature12373
bash scripts/fetch_bibtex.sh 2301.07041
bash scripts/fetch_bibtex.sh 10.1145/… 1906.08237 --append --output references.bib
```

Auto-detects DOI vs arXiv-style IDs.

---

## LaTeX quality and analysis

| Goal | Command |
|------|---------|
| Lint (chktex + [`.chktexrc`](../../../latex-document-skill/.chktexrc)) | `bash scripts/latex_lint.sh doc.tex` |
| Word count (detex) | `bash scripts/latex_wordcount.sh doc.tex` |
| Stats (figures, tables, cites, …) | `bash scripts/latex_analyze.sh doc.tex` |
| Package presence | `bash scripts/latex_package_check.sh doc.tex` [--install] [--verbose] |
| Citation keys / .bib cross-check | `bash scripts/latex_citation_extract.sh doc.tex --check` |

---

## Resume templates (ATS-oriented)

| File | Best for | Notes |
|------|----------|--------|
| `resume-classic-ats.tex` | Finance, law, government | Maximum ATS safety |
| `resume-modern-professional.tex` | General professional / tech | Subtle styling |
| `resume-executive.tex` | Senior leadership | Multi-page, summary |
| `resume-technical.tex` | Engineering / data | Skills + projects |
| `resume-entry-level.tex` | New grads | Education-first |
| `resume.tex` | Legacy | Photo + tables — **not** ATS-safe |

All modern ATS templates: single column, no graphics for layout, no table-based layout. Details: [resume-ats-guide.md](../../../latex-document-skill/references/resume-ats-guide.md).

---

## STEM and teaching templates (short notes)

- **`homework.tex`** — `\showsolutionstrue` / `\showsolutionsfalse`, problems/solutions, listings, honor code.
- **`lab-report.tex`** — `siunitx`, `pgfplots`, uncertainty tables, structured IMRaD-style sections.
- **`lecture-notes.tex`** — `tcolorbox` theorem colors, TikZ graph macros, good target for **math-notes** PDF→LaTeX profile.
- **`exam.tex`** — `exam` class; MCQ, T/F, fill-in, matching, short, essay; `\printanswers` toggle.

---

## Document type → template (index)

| Request | Template |
|---------|----------|
| Resume ATS-safe | `resume-classic-ats.tex` |
| Resume modern | `resume-modern-professional.tex` |
| Executive resume | `resume-executive.tex` |
| Technical resume | `resume-technical.tex` |
| Entry-level resume | `resume-entry-level.tex` |
| Homework | `homework.tex` |
| Lab report | `lab-report.tex` |
| Lecture notes | `lecture-notes.tex` |
| Thesis | `thesis.tex` |
| Academic CV | `academic-cv.tex` |
| Report | `report.tex` |
| Cover letter | `cover-letter.tex` |
| Invoice | `invoice.tex` |
| Paper + bib | `academic-paper.tex`, `references.bib` |
| Book | `book.tex` |
| Poster portrait / landscape | `poster.tex` / `poster-landscape.tex` |
| Cheat sheets | `cheatsheet.tex`, `cheatsheet-exam.tex`, `cheatsheet-code.tex` |
| Business letter | `letter.tex` |
| Exam | `exam.tex` |
| Slides | `presentation.tex` |
| Fillable PDF source | `fillable-form.tex` |
| Conditional doc | `conditional-document.tex` |
| Mail merge letter | `mail-merge-letter.tex` |
| Legacy resume | `resume.tex` |

---

## LaTeX gotchas (expanded)

- **Special chars:** `% $ & # _ { } ~ ^ \` need escaping or macro context; URLs often need `\url{}` + `url` or `hyperref`.
- **Comparisons in text:** `<` `>` break T1 text — use `$<$` `\textless` `\textgreater` or math.
- **Dates:** ranges use en-dash `2019--2025`.
- **Packages:** `\rowcolor` → `colortbl`; `[H]` → `float`; `\checkmark` → `amssymb`; `\rowcolors` → `[table]{xcolor}` or `colortbl`; `\url` in `.bib` often needs `\usepackage{url}`.
- **hyperref:** usually fine; can conflict with some PDF→LaTeX + theorem reconstructions (`\set@color`) — see root [SKILL.md](../../../latex-document-skill/SKILL.md).
- **Figures in reports:** `\usepackage{float}` + `\begin{figure}[H]` when you need fixed placement; default float `[htbp]` often enough.

### Minimal preamble pattern (extend per doc)

```latex
\documentclass[11pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{geometry}
\usepackage{hyperref}
\usepackage{xcolor}
\usepackage{graphicx}
\usepackage{tabularx}
\usepackage{colortbl}
\usepackage{enumitem}
\usepackage{titlesec}
```

Snippets for charts, boxes, bilingual, watermarks: [code-patterns.md](../../../latex-document-skill/references/code-patterns.md).

---

## Full reference index (load on demand)

| Topic | File |
|-------|------|
| Long-form quality | [long-form-best-practices.md](../../../latex-document-skill/references/long-form-best-practices.md) |
| Copy-paste snippets | [code-patterns.md](../../../latex-document-skill/references/code-patterns.md) |
| Every script / PDF CLI | [script-tools.md](../../../latex-document-skill/references/script-tools.md) |
| Bibliography | [bibliography-guide.md](../../../latex-document-skill/references/bibliography-guide.md) |
| Visuals, watermarks, languages | [advanced-features.md](../../../latex-document-skill/references/advanced-features.md) |
| Tables / subfigures | [tables-and-images.md](../../../latex-document-skill/references/tables-and-images.md) |
| pgfplots | [charts-and-graphs.md](../../../latex-document-skill/references/charts-and-graphs.md) |
| matplotlib CLI | [python-charts.md](../../../latex-document-skill/references/python-charts.md) |
| Mermaid | [mermaid-diagrams.md](../../../latex-document-skill/references/mermaid-diagrams.md) |
| Graphviz / PlantUML | [graphviz-plantuml.md](../../../latex-document-skill/references/graphviz-plantuml.md) |
| Debugging | [debugging-guide.md](../../../latex-document-skill/references/debugging-guide.md) |
| PDF/A, accessibility | [accessibility-guide.md](../../../latex-document-skill/references/accessibility-guide.md) |
| Beamer | [beamer-guide.md](../../../latex-document-skill/references/beamer-guide.md) |
| Fonts | [font-guide.md](../../../latex-document-skill/references/font-guide.md) |
| CI / collaboration | [collaboration-guide.md](../../../latex-document-skill/references/collaboration-guide.md) |
| Interactive (forms, merge, diff) | [interactive-features.md](../../../latex-document-skill/references/interactive-features.md) |
| PDF conversion pipeline | [pdf-conversion.md](../../../latex-document-skill/references/pdf-conversion.md) |
| Cheat sheet density | [cheatsheet-guide.md](../../../latex-document-skill/references/cheatsheet-guide.md) |
| Packages | [packages.md](../../../latex-document-skill/references/packages.md) |
| TikZ library catalog | [visual-packages.md](../../../latex-document-skill/references/visual-packages.md) |

---

## End-to-end example

```bash
cd ~/latex-document-skill
mkdir -p outputs
cp assets/templates/resume-classic-ats.tex outputs/my_resume.tex
# edit outputs/my_resume.tex
bash scripts/latex_lint.sh outputs/my_resume.tex
bash scripts/compile_latex.sh outputs/my_resume.tex --auto-fix --preview --preview-dir outputs
```

---

## Journal manuscripts & multi-file papers

For thesis-style or journal submissions (e.g., JAAMAS, split `main.tex` + `sections/`, `tables/`, `figures/`, and supplementary files):

1. **Pair with research-paper-writing skill** for major rewrites, professor feedback, page-budget cuts, or claim-evidence edits. Decide what belongs in the main paper versus appendix/supplement before changing `.tex`.
2. **Map the source tree first.** Read `main.tex` to see the preamble, class file, packages, bibliography command, and `\input{...}` order. Then inspect the relevant section/table files. Do not compile orphan section files.
3. **Build from the manuscript root.** Prefer the bundled compiler when available:
   ```bash
   cd path/to/manuscript
   bash ~/latex-document-skill/scripts/compile_latex.sh main.tex --use-latexmk --preview --preview-dir ./outputs
   ```
   If `latexmk` is unavailable or the project has custom local `.sty`/`.cls` files, compile directly from the same root:
   ```bash
   pdflatex -interaction=nonstopmode -halt-on-error main.tex
   bibtex main        # only if citations need it and the project uses BibTeX
   pdflatex -interaction=nonstopmode -halt-on-error main.tex
   pdflatex -interaction=nonstopmode -halt-on-error main.tex
   ```
4. **Treat the PDF as the source of truth for layout.** After each substantive pass, check page count and convert/read the PDF text:
   ```bash
   pdfinfo main.pdf | rg '^Pages:'
   ~/.claude/skills/reader/.venv/bin/python3 ~/.claude/skills/reader/scripts/reader-convert.py main.pdf
   ```
   Review the converted text for broken sentence flow, duplicated punctuation, bad Unicode extraction (`résumé` becoming accent fragments), dangling references, table text wrapping, and figures/tables interrupting paragraphs.
5. **Scan logs with intent.** Run:
   ```bash
   rg -n 'Warning|Overfull|undefined|Citation|Reference|Float too large|Fatal error|Rerun|Missing character' main.log
   ```
   Prioritize fatal errors, undefined refs/citations, overfull boxes, missing files, and float-too-large warnings. Underfull boxes, class-level caption warnings, and harmless hyperref bookmark warnings can remain if the PDF reads correctly.
6. **Handle floats conservatively.** Prefer `[!htbp]` for normal figures/tables. If a float interrupts a sentence, first rewrite the prose so a complete sentence appears before the float. If order still matters, use an inline `center` block with `\refstepcounter{figure}` or `\refstepcounter{table}` and a manual caption, rather than adding unavailable packages such as `float` or `placeins`. Avoid `[H]` unless the package is installed and the journal class tolerates it.
7. **Move detail out of the main paper when cutting pages.** Keep architecture, claims, key metrics, and conclusions in the main text. Move implementation maps, long route tables, runtime defaults, screenshots, ablations, and audit details to supplementary information. Update table/figure references so the main paper does not point at removed floats.
8. **Project build script.** If the repo has `build_all.sh`, run it after section edits; sync portal PDFs or Overleaf ZIPs only if the repo expects them.
9. **Preflight before submit:**
   ```bash
   rg '\\todo' sections/ main.tex
   bash ~/latex-document-skill/scripts/latex_citation_extract.sh main.tex --check
   bash ~/latex-document-skill/scripts/latex_lint.sh main.tex
   bash ~/latex-document-skill/scripts/latex_wordcount.sh main.tex
   ```
10. **Tables from CSV/JSON exports** — use `csv_to_latex.py`; paste into `tables/` or `sections/` (see [tables-and-images.md](../../../latex-document-skill/references/tables-and-images.md)).
11. **Version diff after rewrite** — `latex_diff.sh old/main.tex new/main.tex --flatten --compile --preview`.
12. **Do not commit** LaTeX auxiliaries (`.aux`, `.log`, `.bbl`, `.blg`, `.out`, `.fdb_latexmk`) unless the project explicitly tracks a generated artifact.

### Manuscript hygiene checklist

- [ ] Author placeholders replaced
- [ ] All `\todo{}` resolved or tracked externally
- [ ] Figure captions self-contained; labels match text
- [ ] Abstract numbers match main results table
- [ ] Agent/system names consistent across §3–§5 and figures
- [ ] PDF page count satisfies the target budget
- [ ] PDF text extraction preserves accents, equations, references, and key file paths well enough for review
- [ ] No figure/table interrupts a sentence or splits a paragraph awkwardly
- [ ] Main paper references only figures/tables still present in the main paper
- [ ] Supplementary PDF compiles if details were moved out of the main paper

---

## Skill sync (maintenance)

| Copy | Path |
|------|------|
| Cursor | `~/.cursor/skills/latex-document/SKILL.md` |
| Claude Code | `~/.claude/skills/latex-document/SKILL.md` |
| Codex | `~/.codex/skills/latex-document/SKILL.md` |
| Bundled repo | `~/latex-document-skill/SKILL.md` (upstream; longer reference) |

When updating this skill, sync **Cursor + Claude + Codex** copies. Operational content lives here; upstream `~/latex-document-skill` holds templates and scripts.

**Last updated:** 2026-06-23

