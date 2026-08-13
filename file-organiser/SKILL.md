---
name: file-organiser
description: |
  Organise files and folders. Analyses a target directory, finds duplicates,
  proposes a logical folder structure, then executes changes only after
  explicit user approval. Never deletes without confirmation.
disable-model-invocation: true
allowed-tools:
  - Bash
  - Read
  - Write
  - AskUserQuestion
---

# File Organiser

Analyse messy directories, propose clear folder structures, and execute
organisation tasks — always with user approval before any changes.

## Safety rules (enforce these without exception)

- Never delete a file without showing exactly what will be deleted and getting confirmation
- Never move or rename without showing the proposed changes first
- If unsure what a file is, ask before touching it
- Log every move: `old/path -> new/path`
- On filename conflict at destination, stop and ask — never silently overwrite


## Step 1: Clarify scope

Ask if not already clear:
- Which directory? (default: current directory)
- What's the problem — scattered files, duplicates, no structure, starting fresh?
- Anything to leave alone? (active projects, specific folders or file types)
- Depth: quick tidy or full restructure?


## Step 2: Analyse

```bash
# Structure overview
ls -la "$TARGET"

# File type counts
find "$TARGET" -maxdepth 2 -type f \
  | sed 's/.*\.//' | tr '[:upper:]' '[:lower:]' \
  | sort | uniq -c | sort -rn | head -20

# Largest files
du -sh "$TARGET"/* 2>/dev/null | sort -rh | head -20

# Date range (macOS — note: -printf is GNU find, not macOS find)
# Use stat instead on macOS:
find "$TARGET" -maxdepth 2 -type f -exec stat -f '%Sm %N' -t '%Y-%m-%d' {} \; 2>/dev/null \
  | sort | head -5
find "$TARGET" -maxdepth 2 -type f -exec stat -f '%Sm %N' -t '%Y-%m-%d' {} \; 2>/dev/null \
  | sort -r | head -5
```

Report plainly:
- Total file count and size
- File type breakdown
- Date range
- What's wrong (scattered types, cryptic names, no grouping)


## Step 3: Find duplicates (when requested or obviously an issue)

```bash
# Exact duplicates by hash (macOS — uses md5, not md5sum)
find "$TARGET" -type f -print0 | xargs -0 md5 2>/dev/null \
  | awk -F'= ' '{print $2, $1}' | sort | uniq -D -w32

# Same filename in multiple locations (macOS-compatible, no -printf)
find "$TARGET" -type f | awk -F/ '{print $NF}' | sort | uniq -d
```

For each duplicate set show: all paths, sizes, dates, and which to keep (prefer:
most recent, most descriptive name, most logical location). Ask per-set before deleting.


## Step 4: Propose structure

Always show the full plan before executing:

```
Proposed layout for ~/Downloads
================================
Downloads/
├── docs/          <- 34 PDFs, DOCX, TXT
├── images/        <- 89 JPG, PNG, SVG
├── installers/    <- 12 DMG, PKG, EXE
├── archive/       <- 56 files not opened in 6+ months
└── unsorted/      <- 18 ambiguous files needing your decision

Changes:
- Move 34 document files -> docs/
- Move 89 image files -> images/
- Move 12 installer files -> installers/
- Move 56 old files -> archive/
- Leave 18 ambiguous files in unsorted/ for review

Nothing deleted yet. Proceed? (yes / no / adjust)
```

Wait for explicit approval.


## Step 5: Execute

Work in batches. Log every action:

```bash
mkdir -p "$TARGET/docs" "$TARGET/images" "$TARGET/installers" "$TARGET/archive"

# Move with log
echo "Moving: $FILE -> $DEST" && mv "$FILE" "$DEST"
```

Stop on conflict. Confirm before each batch.

### macOS gotchas

- `rmdir` fails if `.DS_Store` lingers — always `rm -f dir/.DS_Store` before `rmdir`
- Case-insensitive filesystem (APFS default): `mv Medical medical` is a no-op or
  prompts "overwrite?". To lowercase-rename, do a two-step:
  `mv Medical _medical && mv _medical medical`
- Quote all paths with spaces in `mv`/`rm` — filenames like "Friend Resumes" break
  unquoted glob expansion


## Step 6: Summary

Report what happened, nothing more:

```
Done.
- Created 4 folders
- Moved 191 files
- 18 files left in unsorted/ for review
- 0 files deleted
```


## Patterns by directory type

**Downloads**: group by type (docs, images, installers, archives). Files older than
3 months and not an active project go to `archive/`.

**Documents**: group by purpose (work, personal, reference), then project or date within.
Don't rename unless the existing name is cryptic.

**Projects/code**: separate active from inactive. Move anything untouched 6+ months to
`archive/YYYY/`. Consolidate `project-v2`, `project-old`, `project-final` into one folder.

**Photos**: use EXIF date if available, else modification date. Structure: `YYYY/MM/`.
Files with no reliable date go to `undated/`.

```bash
# Extract EXIF date (requires exiftool)
exiftool -DateTimeOriginal "$FILE"
```


## Naming — apply only when asked or when names are genuinely cryptic

- Dates first: `2024-10-17-meeting-notes.md`
- Lowercase with hyphens, no spaces
- Drop download artifacts: `report-final-v3 (1).pdf` → `report.pdf`
- Don't rename files that already have clear names


## What not to do

- Don't rename just for consistency — it breaks links
- Don't create nesting deeper than 3 levels
- Don't move files that look active without asking
- Don't add motivational closing lines to output


<!-- BEGIN OFFICE ADDITIONS office:/Users/harshkashyap/Downloads/skills @ 2026-08-13 (SKILL.md) -->
description: Organise files and folders by analysing a target directory, proposing a logical structure, and executing only after explicit user approval. Never delete files without confirmation.
- Don't split a set of cross-linked files — files that reference each other by relative path (e.g. an HTML index linking sibling HTMLs, a doc and its companion .md) must move together and stay siblings, or the links break silently. After such a move, grep the moved files for relative paths and fix any that now point wrong, plus references in companion files and memory.
<!-- END OFFICE ADDITIONS -->
