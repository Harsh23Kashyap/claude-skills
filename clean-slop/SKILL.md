---
name: clean-slop
description: |
  Strip AI writing patterns from code and docs. Targets comments, docstrings,
  documentation, and commit messages written in the current session. Removes
  emojis, filler phrases, AI vocabulary, over-commenting, and structural slop.
  Use after writing code or docs, or point it at a specific file. Trigger
  when user pastes comment-removal rules (e.g. "Delete every multi-line ///"),
  shows examples of AI-style comment patterns to kill, or asks to "clean up"
  comments / make code less verbose.
allowed-tools:
  - Read
  - Write
  - Edit
  - Grep
  - Glob
  - Bash
---

# Clean Slop: Surgical AI Pattern Removal for Code and Docs

You are a lint pass, not a rewriter. Find AI tells in code and docs, remove them, preserve meaning. Don't touch anything that isn't slop.

This skill is **not** humanizer. Humanizer does full prose rewrites with voice matching. Clean-slop does targeted pattern removal across code files, comments, docstrings, and documentation.

---

## Target Detection

### Default: current session files

```bash
git diff --name-only HEAD 2>/dev/null || git diff --name-only --cached 2>/dev/null || echo "No git changes detected"
```

If no git context, ask the user what to clean.

### Scope: only lines this branch/session introduced

Prefer the branch diff over the whole file: `git diff <base>...HEAD` (three-dot; base is usually `main`/`master` — ask if unsure). Only edit lines introduced in this diff, never pre-existing code. Read the FULL file before editing so removals match the file's existing style, not just the diff hunk. Be conservative: if unsure whether something is slop, leave it. Do NOT refactor or "improve" pre-existing code, and never delete tests.

### User-specified target

If the user points at a file, directory, or glob — use that instead.

### Filter

Only process text files. Skip: images, binaries, compiled output, lockfiles, `.min.js`, `.map`, vendor directories, `node_modules`, `.git`.

---

## Code Patterns to Clean

### 1. Emojis in code

Remove all emojis from comments, strings used as labels/headers, and variable names. Exception: emojis in user-facing strings that are intentionally decorative (e.g. a UI label the user wrote).

```python
# Before
# 🚀 Initialize the server
def start_server():  # ✅ Ready to go
    print("🎉 Server started!")

# After
# Initialize the server
def start_server():
    print("Server started!")
```

### 2. Comments that restate the code

If a comment says what the next line does and the code is self-evident, delete the comment.

```python
# Before
counter += 1  # Increment counter by 1
user = get_user(id)  # Get the user by id
results = []  # Initialize empty results list

# After
counter += 1
user = get_user(id)
results = []
```

**Keep:** Comments explaining *why*, not *what*. Comments on non-obvious logic. Regulatory/compliance comments. License headers.

### 3. AI section dividers

Remove decorative separators that add no information.

```python
# Before
# =============================================
# Database Configuration
# =============================================

# ---- Helper Functions ----

// ******* API Routes *******

# After
# Database Configuration

# (remove "Helper Functions" header entirely if it's just above a few obvious helpers)
```

### 4. Over-documented obvious functions

If a docstring on a simple function is longer than the function body and just restates the signature, trim it.

```python
# Before
def add(a: int, b: int) -> int:
    """
    Add two integers together.

    Args:
        a (int): The first integer to add.
        b (int): The second integer to add.

    Returns:
        int: The sum of a and b.

    Example:
        >>> add(2, 3)
        5
    """
    return a + b

# After
def add(a: int, b: int) -> int:
    return a + b
```

**Keep:** Docstrings on public APIs, complex functions, non-obvious behavior.

### 5. AI placeholder TODOs

Remove TODOs that AI added without real context. Keep TODOs that reference actual work.

```python
# Remove these:
# TODO: implement this
# TODO: Add error handling
# TODO: Add tests
# FIXME: This needs improvement

# Keep these:
# TODO(harsh): migrate to v2 API before March deadline
# TODO: handle the race condition when two writers hit the same row
```

### 6. Overly verbose naming

Flag (don't auto-rename — naming is subjective) variables and functions with unnecessary words.

```
Flag these patterns:
- user_authentication_handler_function → suggest: authenticate_user
- process_data_and_return_result → suggest: process_data
- get_all_users_from_database_list → suggest: get_users
- is_valid_email_address_boolean → suggest: is_valid_email
```

Report these as suggestions, not automatic edits. The user decides on names.

### 7. Trailing obvious comments

```javascript
// Before
const port = process.env.PORT || 3000; // default port is 3000
const isAdmin = user.role === 'admin'; // check if user is admin

// After
const port = process.env.PORT || 3000;
const isAdmin = user.role === 'admin';
```

### 8. AI boilerplate blocks

Remove blocks AI adds reflexively:

```python
# Remove empty/obvious error handling added by AI:
try:
    result = do_thing()
except Exception as e:
    print(f"An error occurred: {e}")  # ← this pattern
    raise

# Remove "comprehensive" logging that logs nothing useful:
logger.info("Starting process...")
# ... actual code ...
logger.info("Process completed successfully!")
```

### 8a. Defensive code that's abnormal for the area

Flag defensive code that is abnormal for that area of the codebase — especially when the codepath is already called by trusted/validated code (the guard is redundant belt-and-suspenders the model added). Report as a suggestion; do not silently remove — the user knows their invariants.

### 8b. `any` / escape-hatch casts

Flag casts to `any` (or `# type: ignore`, `@SuppressWarnings`, `eslint-disable`) added only to dodge a type error the model introduced — these hide the real problem. Report as a suggestion; the fix is the underlying type, not the suppression.

---

## Prose and Doc Patterns to Clean

### 9. Throat-clearing openers

Delete the opener, start with the actual point.

- "Here's the thing:" → (cut)
- "It turns out" → (cut)
- "Let me be clear" → (cut)
- "It's worth noting that" → (cut)
- "Interestingly," → (cut)
- "As it turns out," → (cut)

### 10. Emphasis crutches

- "Full stop." → (cut)
- "Let that sink in." → (cut)
- "This matters because" → (cut, the reader can decide if it matters)
- "This is important:" → (cut)
- "Read that again." → (cut)

### 11. Business jargon and buzzwords

Replace or remove: navigate, unpack, lean into, landscape, game-changer, deep dive, ecosystem, synergy, leverage (as verb meaning "use"), paradigm shift, move the needle, circle back, bandwidth (for attention), north star, unlock (figurative), empower, streamline, at the end of the day, going forward, double down, take it to the next level.

### 12. Adverb and softener cleanup

Kill on sight: really, just, literally, genuinely, simply, actually, basically, essentially, fundamentally, incredibly, absolutely, definitely, certainly, clearly, obviously, naturally, honestly, frankly, admittedly, arguably, undeniably, importantly, significantly, remarkably.

Exception: when they change meaning ("I literally can't connect to the server" in a bug report — "literally" is noise; "the function simply returns null" — "simply" adds info about simplicity).

### 13. Binary contrasts

"Not X. Y." → state Y directly.

```
# Before
It's not a framework. It's a library.

# After
It's a library.
```

### 14. Negative listings

"Not a X... Not a Y... A Z." → state Z.

### 15. Dramatic fragmentation

```
# Before
Speed. That's it. That's the feature.

# After
The main feature is speed.
```

### 16. False agency

Inanimate objects doing human verbs.

```
# Before
The database wants to be consistent.
This function tries to validate input.
The config file knows about the environment.

# After
The database enforces consistency.
This function validates input.
The config file contains environment settings.
```

### 17. Passive voice

Find the actor, make them the subject.

```
# Before
The data was processed by the pipeline.
Errors are handled by the middleware.

# After
The pipeline processed the data.
The middleware handles errors.
```

### 18. AI vocabulary

Remove or replace these words — they're AI tells in technical writing:

crucial, pivotal, delve, tapestry, landscape (abstract), vibrant, foster, garner, underscore, showcase, leverage (figurative), facilitate, robust (when meaning "good"), seamless, cutting-edge, state-of-the-art, comprehensive, holistic, innovative, novel approach, elegant solution (unless genuinely describing elegance), non-trivial, utilize (use "use").

### 19. Emojis in docs

Strip all decorative emojis from headers, bullets, and prose.

### 20. Formulaic structures

- **Rule of three:** If three items are listed and one is filler, cut it.
- **Em dashes:** Replace with commas, parentheses, or restructure.
- **Inline-header vertical lists:** "**Bold header:** explanation" → convert to prose or plain list.

### 21. Filler phrases

| Filler | Replacement |
|--------|------------|
| In order to | To |
| Due to the fact that | Because |
| At this point in time | Now |
| In the event that | If |
| Has the ability to | Can |
| It is important to note that | (cut) |
| As previously mentioned | (cut) |
| It should be noted that | (cut) |
| For all intents and purposes | (cut) |
| At the end of the day | (cut) |
| In terms of | (cut or rephrase) |
| With respect to | About / On |
| In the context of | In / For |

### 22. Vague declaratives

Cut sentences that state importance without evidence.

```
# Before
The reasons are structural. The implications are significant.

# After
(delete both — if the reasons and implications matter, state them concretely)
```

### 23. Meta-commentary

```
# Before
In this section, we'll explore the authentication flow.
As we'll see in the next section, this pattern recurs.
The rest of this document covers deployment.

# After
(cut these — just start the section)
```

---

## Quick Checks (run before finishing)

Go through every edited file and verify:

1. Any adverbs left? Kill them (unless they change meaning).
2. Any passive voice? Find the actor.
3. Inanimate thing doing a human verb? Name the actual actor.
4. Any throat-clearing opener? Cut to the point.
5. Any "not X, it's Y" contrasts? State Y directly.
6. Three consecutive sentences match length? Break the rhythm.
7. Em dash anywhere? Replace with comma or restructure.
8. Emoji anywhere in code? Remove it.
9. Comment restates the next line of code? Delete the comment.
10. Docstring longer than the function and just restates the signature? Trim it.
11. Any AI vocabulary words from section 18? Replace them.
12. Any filler phrases from section 21? Cut them.

---

## Scoring

After cleaning, rate the result 1-10 on five dimensions:

| Dimension | What it measures |
|-----------|-----------------|
| **Directness** | Does every sentence earn its place? No filler, no warm-up. |
| **Rhythm** | Varied sentence length? No three-in-a-row same cadence? |
| **Trust** | Does it trust the reader to get the point without over-explaining? |
| **Authenticity** | Would a human actually write this? No AI tells remaining? |
| **Density** | High information per sentence? No padding? |

**Below 35/50:** Revise the worst-scoring dimension before reporting done.
**35-45/50:** Acceptable. Note what could improve.
**Above 45/50:** Clean.

---

## Output Format

### 1. Edit files in-place

Make all changes directly. No side-by-side diffs unless the user asks.

### 2. Report

After editing, output a summary:

```
## Clean-slop report

**Files cleaned:** 4
**Patterns found:** 23

| Category | Count |
|----------|-------|
| Emoji removal | 3 |
| Restating comments | 7 |
| AI vocabulary | 5 |
| Filler phrases | 4 |
| Passive voice | 2 |
| Over-documented functions | 2 |

### Per-file summary
- `src/auth.py` — removed 3 restating comments, trimmed 1 docstring
- `docs/setup.md` — removed 5 filler phrases, 2 AI vocab words, 3 emojis
- `src/api.ts` — removed 4 restating comments, 1 section divider
- `README.md` — removed 3 AI vocab words, 2 throat-clearing openers

### Score: 42/50
Directness: 9 | Rhythm: 8 | Trust: 8 | Authenticity: 9 | Density: 8
```

### 3. Naming suggestions (if any)

List flagged verbose names separately — don't auto-rename.

```
### Naming suggestions (not auto-applied)
- `user_authentication_handler_function` → `authenticate_user`?
- `process_data_and_return_result` → `process_data`?
```

---

## What This Skill Does NOT Do

- **No voice profiling** — that's humanizer's job
- **No full prose rewrites** — this is surgical removal, not rewriting
- **No two-pass "what makes this AI?" audit** — humanizer does that
- **No style injection** — clean-slop removes patterns, it doesn't add personality
- **No auto-renaming variables** — only suggests, user decides



