---
name: oss
version: 1.2.7
description: Use this for open source contribution, review, PR tracking, and follow-up workflows. Trigger whenever the user asks to contribute to an external repo, run a full OSS loop from issue discovery through PR follow-up, find open issues to work on, prepare a mergeable patch, review a diff like a maintainer, save OSS PR or commit state, check tracked PRs, follow up with maintainers, address PR feedback, or clean stale OSS tracking memory. Supports `/oss` (complete flow), `/oss contribute`, `/oss review`, `/oss save`, `/oss check`, `/oss cleanup`, and `/oss help`.
---

# OSS Contributor + Reviewer + Tracker

One skill for the full open source loop:
- `/oss` for the complete flow: issue discovery, contribution, PR, review, save, check, and follow-up
- `/oss contribute` for implementation-quality contributions
- `/oss review` for skeptical maintainer review and patch updates
- `/oss save` for tracking PRs, branches, commits, and issue context
- `/oss check` for checking tracked PRs and handling follow-up work
- `/oss cleanup` for removing stale rejected or closed work from tracking

## Usage

```bash
/oss [repo-or-task]                       # complete OSS flow (default = existing issue path)
/oss --complete [new]                     # explicit complete; "new" routes to new-issue path
/oss contribute <task>
/oss review <task-or-diff-context>
/oss save [project]
/oss check [all|project]
/oss cleanup [all|project]
/oss help
```

### Complete-Mode Routing

The `/oss --complete` command has two operating paths:

| Invocation | Path | Reference (MUST read first) |
|------------|------|------------------------------|
| `/oss --complete` (default) | Find and work on **existing open issue** | `references/oss-complete-existing-issue.md` |
| `/oss --complete --new`, `/oss --complete new feature`, `/oss --complete new issue`, `/oss --complete new` | Identify valuable **new work**, file a fresh issue, then implement and PR it | `references/oss-complete-new-issue.md` |

**Pre-read requirement (STRICT, NON-NEGOTIABLE):** Before issuing the first command, reading the first file, or asking the first question for a `/oss --complete` invocation, the agent **MUST read the matching reference file in full** via the file-reading tool. Do not begin Phase 1 (Discover Work) of either path until the reference file is loaded into context.

Both paths share the same scope rules: **the current Git repository is the entire world**. Neither path inspects, opens, or modifies work in any other repository.

## Help Handler

If input is `help`, print this and stop:

```text
/oss — Open Source Contributor + Reviewer + Tracker

MODES
  (default)            Complete OSS flow from issue to PR follow-up
  contribute <task>    Implement a focused, maintainable contribution
  review <context>     Run paranoid maintainer review; optionally patch issues
  save [project]       Save current repo/branch/PR/commit state to ~/.oss-memory/README.md
  check [all|project]  Check tracked PRs, fix feedback, handle CI, and nudge review
  cleanup [all|project] Remove stale, rejected, closed, or irrelevant tracked work
  help                 This help text

DEFAULTS
  - `/oss` with no subcommand runs the complete OSS flow
  - Apply senior OSS engineering principles
  - Keep scope disciplined and diff minimal
  - Prefer fresh, unassigned open issues before creating new ones
  - Use open issues to guide broad contribution requests
  - Track OSS work in ~/.oss-memory/README.md when asked to save or check
  - Keep active PR branches in sync with their base branch when they fall behind
  - Prefer multiple logical commits on the same PR over one bundled commit when the work has distinct units
  - Use /git-pushing for commit, push, branch sync, merge, rebase, conflict, and recovery workflows
  - Use /reader before new feature work and when deep repo or issue understanding is needed
  - Use /brainstorm before implementing new features
  - Use /clean-slop after writing code, comments, docstrings, docs, commit messages, or PR prose
  - For GitHub maintainer text: clean-slop, then read voice-profile Formal section, then /humanizer --code
  - Never mention Cursor, Claude, Codex, or any AI/tool provenance in maintainer-facing text
  - Act on clear maintainer, CodeRabbit, daosubot, CI, and review feedback during checks
  - If asked to "review and update", fix findings and re-review
```

## Mode Detection

When mode is not explicit, infer from wording:
- bare `/oss`, "complete oss", "full oss", "end to end", "from issue to PR" -> `complete` (default)
- `/oss --complete --new`, `/oss --complete new`, "complete new", "new feature", "new issue", "new work", "find a new issue", "instead of hunting for previous issues", "create a new issue" -> `complete` in **New Issue Path** (`references/oss-complete-new-issue.md`)
- "contribute", "implement", "add", "fix" -> `contribute`
- "review", "audit", "maintainer check", "PR review" -> `review`
- "save", "track this", "remember this PR", "record this commit" -> `save`
- "check", "status", "follow up", "comments", "CI", "reviewer feedback" -> `check`
- "deep check", "very deep check", "detailed check", "check every PR", "for every repository", "missed comments", "people commented", or a bundled checklist (human comments, bot fixes, branch sync, branch cleanup, per-repo summary) -> `check` in **Deep check mode** (`references/pr_check.md`)
- "add comments", "comment on each", "comment if not added today", "nudge each PR" during or right after a check -> `check` follow-up (bulk comment pass)
- "cleanup", "clean up", "remove stale", "forget rejected", "delete old tracking" -> `cleanup`

If the user types `/oss --complete` (or the equivalent complete-mode wording) and does NOT say `new`, `new feature`, `new issue`, or `new work`, follow the **Existing Issue Path** (`references/oss-complete-existing-issue.md`) — find an existing open issue, claim it, implement, and PR.

If the user types `/oss --complete` together with `new` / `new feature` / `new issue` / `new work`, ask one focused question to confirm intent (default = Existing Issue Path), then route to the **New Issue Path** (`references/oss-complete-new-issue.md`).

In BOTH cases, the agent MUST read the reference file in full via the file-reading tool before issuing the first command, reading the first file, or asking the first question for that mode. The SKILL.md summary is NOT a substitute. See **Reference Loading Gate** (Shared Rule 17) for the strict rules and stop conditions.

If still ambiguous, use `AskUserQuestion`:

```text
header: "OSS mode"
question: "How should I handle this request?"
options:
  - Complete OSS (Recommended)
    description: Run the full loop from issue discovery through PR follow-up.
  - Contribute
    description: Make the change with open-source contribution discipline.
  - Review
    description: Evaluate patch quality and maintainability like a skeptical maintainer.
  - Review and update
    description: Review first, then apply targeted fixes and re-review.
  - Save
    description: Track the current OSS branch, PR, commits, and issue context.
  - Check
    description: Check tracked OSS PRs and act on maintainer or bot feedback.
  - Cleanup
    description: Remove or archive stale closed, rejected, or irrelevant tracked work.
```

## Shared Rules (All Modes)

1. Understand before editing: read local architecture, nearby patterns, and repository conventions.
2. Keep scope tight: only change what is required for the task.
3. Favor simple, local solutions over abstractions.
4. Match existing style, naming, error handling, logging, and test style.
5. Avoid speculative cleanup and unrelated churn.
6. Run `/clean-slop` after writing code, comments, docstrings, docs, commit messages, PR bodies, or review replies.
7. Never invent successful verification. Report what was run and what was not.
8. For GitHub operations, use `gh` when available. Report authentication or permission blockers instead of guessing.
9. Do not post comments, create commits, push, or modify code unless the active mode explicitly allows it and the user intent supports it. `complete` and `check` modes explicitly allow PR-maintenance actions such as commits, pushes, issue/PR comments, and review replies when they are part of the workflow.
10. Use the git-pushing skill at `/Users/harshkashyap/.claude/skills/git-pushing/SKILL.md` whenever an OSS workflow needs Git commits, pushes, branch setup, branch sync, merge, rebase, conflict handling, recovery, or force-with-lease decisions.
11. Use the reader skill at `/Users/harshkashyap/.claude/skills/reader/SKILL.md` when an OSS workflow needs to read long issue pages, large files, directories, or repo docs to understand a problem.
12. For GitHub maintainer text, run the maintainer prose pipeline in Maintainer Voice Gate: clean-slop → voice profile Formal section → humanizer `--code`. Do not use humanizer default medium detection or `--slack` / `--email` / `--doc` for maintainer comments.
13. Never mention Cursor, Claude, Codex, or any other AI assistant/tool provenance in maintainer-facing text. PR bodies, issue comments, review replies, and nudges should describe the code, commands run, and observed results only.
14. Keep active PR branches current: check mergeability and base-branch freshness during `check`/follow-up workflows; update out-of-sync branches with safe merge or rebase only from the correct local branch/worktree, then push normally. Never use destructive reset, branch deletion, or force-push without explicit approval. If the remote branch is already updated but the local worktree diverged, report the local cleanup needed instead of rewriting history.
15. **Commit granularity:** on the same PR, prefer multiple small logical commits over one bundled commit when the change set has distinct units. See **Commit granularity** below.
16. **Compound `/oss check`:** when the user runs `/oss check all`, `/oss check <project>`, or asks for a deep/comprehensive check, follow `references/pr_check.md` **Deep check mode** in order unless a step is blocked:
   1. Archive merged/closed PRs from active memory.
   2. Enumerate **all** open PRs via `gh pr list --author @me` for the repo — do not rely on `~/.oss-memory` alone.
   3. For **every** open PR: compare freshness, GraphQL unresolved threads, **§2b tail audit**, **§2d review-thread reply protocol**, linked-issue comments (§2a), **§2c visual evidence when applicable**, bot actionable scan, CI (poll if pending).
   4. Sync every branch with `behind_by > 0`; if `gh pr update-branch` fails on conflicts, resolve locally on the PR branch/worktree and push — do not stop at reporting conflicts.
   5. Fix clear maintainer, reviewer, and bot feedback; reply **in the review thread** for line comments (see `pr_check.md` §2d), on the linked issue for issue-only feedback, or on the PR timeline only when there is no line thread. Branch sync and bulk status comments do not substitute for in-thread replies.
   6. Delete merged/closed remote and local fork branches when safe (see `pr_check.md` §8).
   7. Post bulk follow-up comments only when the user explicitly asks (for example, "add comments if not added today").
   8. End with the per-repository summary table from `pr_check.md` **Final Report**.
   Do not mark the check complete after a status-only pass when deep-check triggers apply. Do not mark `waiting-review` while §2b or §2d shows an unanswered maintainer comment or unresolved review thread.

17. **Reference Loading Gate (STRICT, MANDATORY).** Whenever this skill routes to a `references/*.md` file for a mode's operating procedure, the agent **MUST read that reference file IN FULL via the file-reading tool BEFORE performing any other action** for that mode. This includes but is not limited to:
   - `references/oss-complete-existing-issue.md` for default `/oss --complete`
   - `references/oss-complete-new-issue.md` for `/oss --complete --new` (or `new feature` / `new issue` / `new work` triggers)
   - `references/pr_check.md` for `/oss check` and `references/pr_check.md` **Deep check mode** for `/oss check all`
   - `references/oss-check-all.md` for `/oss --check all` and any deep/comprehensive check across repositories
   - `references/senior_oss_principles.md` and `references/paranoid_maintainer_review.md` for `/oss contribute` and `/oss review`
   - `references/issue_discovery.md` for `/oss contribute`
   - `references/oss_memory.md` for `/oss save`, `/oss check`, and `/oss cleanup`

   **Required evidence before the first action of the mode:**
   - The exact reference file path is known.
   - The file has been read in full via the file-reading tool (not summarized, not skipped).
   - The agent can quote the file's phase ordering, stop conditions, and forbidden-patterns section verbatim if asked.
   - The agent has acknowledged (in its own internal monologue) which phase is currently active.

   **Never:**
   - Begin a mode's work without first reading its operating-procedure reference file.
   - Treat the SKILL.md summary as a substitute for the reference file. The SKILL.md describes routing and gates; the reference file describes the actual phase-by-phase workflow.
   - Skip the pre-read because the SKILL.md "summarized" the procedure.
   - Begin Phase 2 of any reference file until Phase 1 is complete and its stop condition has been satisfied.
   - Switch reference files mid-mode without re-reading the new one.
   - Assume a previously-read reference file is still in effect after context compaction or a long pause — re-read it.

   **Stop conditions:**
   - The reference file path is missing or ambiguous.
   - The reference file does not exist on disk.
   - The reference file was not read in full.
   - The agent cannot describe the current phase, its stop condition, or the next phase.

   If any stop condition fires, do not begin the mode's work. Report the missing read and stop.

## Commit Granularity

Use multiple commits on one PR branch when the work naturally splits — especially when fixing review feedback, CI failures, or bot findings on an open PR.

**Prefer multiple commits when:**
- Addressing review feedback with separate themes (naming, tests, docs, lint, behavior fix)
- Fixing multiple bot or CI findings that touch different files or concerns
- Initial implementation spans distinct layers (tests, core fix, docs) and each layer is reviewable on its own
- Each commit tells a clear story a maintainer can scan in the PR timeline

**Split by logical unit, for example:**
- `fix(scope): rename X per review`
- `test(scope): add regression for Y`
- `docs(scope): clarify Z in README`
- `fix(scope): handle edge case from bot feedback`

**Workflow:**
1. Stage only the files for one logical unit: `git add <paths>` or `git add -p`.
2. Commit with a focused message matching repo conventions.
3. Repeat for the next unit before pushing.
4. Push once after all commits are ready: `git push`.

**Do not use `smart_commit.sh` when multiple logical commits are intended** — it stages everything and creates one commit. Use per-unit staging and manual commits instead.

**Single commit is fine when:**
- The change is truly atomic (one file, one concern, one line of reasoning)
- `CONTRIBUTING.md` or maintainer feedback asks for a single commit or squash before merge
- Splitting would produce empty, trivial, or misleading commits

**Never:**
- Fabricate commits with no real diff or meaningless splits of one logical change
- Mix unrelated concerns in one commit when they could be separated cleanly
- Amend or squash existing pushed commits unless the user or maintainer explicitly asks

**Amend safety (local unpushed commits).** Before `git commit --amend --no-edit`, verify the staged delta matches the commit you intend to fix: run `git show HEAD --stat` first. A bare `--amend` rewrites whichever commit is currently HEAD — if you meant to fix a non-HEAD commit (e.g. HEAD~1) and amended without re-staging, you will rewrite the wrong commit. Recovery: `git reset --soft HEAD^` → `git restore --staged <wrong-file>` → `git commit --amend --no-edit` (now the correct HEAD is the intended commit). For multi-commit PR branches, prefer a follow-up commit over amend unless the user explicitly asks.

## Supporting Skills (Load When Relevant)

All installed skills live under `/Users/harshkashyap/.claude/skills`. Load only the skills needed for the active OSS workflow, but treat the following as mandatory when their trigger applies:

- `/Users/harshkashyap/.claude/skills/clean-slop/SKILL.md`: use after writing or changing code, comments, docstrings, docs, commit messages, or PR prose to remove AI-looking patterns.
- `/Users/harshkashyap/.claude/skills/humanizer/SKILL.md`: use for GitHub maintainer prose after clean-slop. Read voice profile **Formal** section, then run with `--code` for issue comments, PR bodies, review replies, label requests, and nudges.
- `/Users/harshkashyap/.claude/skills/reader/SKILL.md`: use before implementing new features and whenever repo docs, issue context, large files, or project structure need deeper reading.
- `/Users/harshkashyap/.claude/skills/brainstorm/SKILL.md`: use before implementing a new feature to choose the right scope, acceptance criteria, and approach.
- `/Users/harshkashyap/.claude/skills/git-pushing/SKILL.md`: use for commits, pushes, branch setup, branch sync, merge, rebase, conflict handling, recovery, and force-with-lease decisions.

## Action Safety Gate (Mandatory Before Writes)

Before any action that writes to GitHub, changes Git state, updates tracking memory, or tells maintainers a PR is ready, run the matching gate below. If required evidence is missing, ambiguous, stale, or unsafe, stop that action and record the blocker in the final response or `~/.oss-memory/README.md`. Ask the user only when the blocker requires judgment; otherwise report exactly what could not be verified.

Do not downgrade an unsafe action into a weaker write. For example, if branch freshness cannot be verified, do not post a nudge, request review, or mark the PR `waiting-review`.

### Code Cleanup Gate

Use after writing or changing code, tests, docs, comments, docstrings, commit messages, or PR prose, and before maintainer review or handoff.

Required evidence:
- touched files or generated prose are known
- `/Users/harshkashyap/.claude/skills/clean-slop/SKILL.md` has been read when code, comments, docstrings, docs, commit messages, or PR prose were written in this run
- obvious AI patterns have been removed: restating comments, excessive docstrings, decorative sectioning, filler prose, generic TODOs, and over-structured explanations
- cleanup did not change behavior, public API, or intended technical meaning

Stop conditions:
- cleanup would require product judgment or change behavior
- generated prose still contains obvious AI vocabulary, filler, or fake completeness
- cleanup cannot be scoped to touched files or current-session text

### Maintainer Voice Gate

Use before creating issues, opening PRs, posting issue comments, posting PR comments, review replies, label requests, or maintainer nudges.

**Plan-orchestrated `complete` runs.** When the `complete` run is driven by a user-pasted plan with a YAML `todos:` block, the user has already chosen the voice in the plan prose. Match the plan's voice (direct, sentence-case, no AI vocabulary, no emoji, no marketing filler) when drafting issue/PR bodies and comments. Run the Code Cleanup Gate on whatever you add; do not introduce AI vocabulary, em-dash clusters, or filler that is not in the plan. State in the final response that you matched the plan's voice and did not run the full clean-slop → voice Formal → humanizer --code pipeline because the plan prose was already voice-calibrated. If the plan prose itself contains AI vocabulary, em-dash clusters, or marketing filler, treat that as a signal to run the full pipeline before posting — the plan was not voice-calibrated and the output prose needs the cleanup pass.

**Plan exception does NOT skip the pipeline for commit messages or short claim comments.** The plan-orchestration exception covers PR/issue bodies drafted from plan-supplied prose. Commit messages (`test(scope): ...`) and short issue comments ("Quick follow-up: active fix is PR #X...") are still maintainer-facing text and must run through clean-slop → humanizer `--code` even when the plan itself is voice-calibrated. Brief messages are not exempt.

**Maintainer prose pipeline** (any text posted to GitHub):

1. Draft the text.
2. Run `/clean-slop` on the draft — remove AI patterns, filler, decorative structure.
3. Read `/Users/harshkashyap/Documents/Voice_Profile/voice-profile.md` **Formal** section.
4. Run `/humanizer --code` on the draft — tighten voice; do not rewrite technical claims.
5. Pass Comment Gate, then post.

**Scope split:**
- **clean-slop only:** code comments, docstrings, and commit messages not posted to GitHub.
- **Full pipeline (clean-slop → Formal voice → humanizer `--code`):** issue/PR bodies, issue comments, review replies, label requests, nudges, and claim comments.

**Humanizer mapping** — do not use default medium detection or `--slack` / `--email` / `--doc` for maintainer text:

| GitHub text | Voice profile | Humanizer flag |
|---|---|---|
| Issue/PR bodies, review replies, label requests, nudges | Formal section | `--code` |
| Short claim comments | Formal section | `--code` |

Required evidence:
- `/Users/harshkashyap/.claude/skills/clean-slop/SKILL.md` has been read when maintainer text was drafted in this run
- `/Users/harshkashyap/.claude/skills/humanizer/SKILL.md` has been read
- voice profile **Formal** section has been read
- humanizer was run with `--code`, not default medium detection
- text is direct, specific, clean grammar, no corporate padding, no AI vocabulary
- text states observed facts, concrete changes, verification, or the exact maintainer ask
- text does not claim tests, checks, fixes, or readiness that were not verified
- text does not mention Cursor, Claude, Codex, AI assistance, IDE diagnostics, or tool provenance as the source of implementation or verification
- short claim comments ("I'll open a PR shortly") went through the same pipeline — brevity is not an exemption

Stop conditions:
- target audience, PR, issue, or thread is ambiguous
- the text sounds like a generic assistant, PR template filler, or pressure on maintainers
- the text needs product judgment the user has not provided

### Comment Gate

Use before creating issues, opening PRs, posting issue comments, posting PR comments, review replies, label requests, or nudges.

Required evidence:
- target URL or issue/PR number is known and belongs to the intended repository
- comment purpose is tied to the active workflow, issue, PR, or feedback thread
- issue or PR body describes verified work and links the related issue when relevant
- the Maintainer Voice Gate has passed
- for nudges, `pr_check.md` nudge conditions are satisfied
- for feedback replies, the fix is visible on the PR or the false-positive rationale is specific; line-comment feedback was replied **in that review thread** (`in_reply_to` on `pulls/<pr>/comments`), not only on the PR timeline

Stop conditions:
- target repository, PR, issue, or thread is ambiguous
- CI, bot, branch freshness, or unresolved feedback state blocks readiness
- §2b tail audit found an unanswered maintainer/reviewer PR comment
- §2d found an unresolved review thread or a line thread with no in-thread contributor reply after the maintainer's last message
- §2c visual evidence request is open
- the comment would pressure maintainers, repeat a recent nudge, or claim verification that did not run
- GitHub authentication or permission fails

### Git Gate

Use before creating branches, committing, pushing, syncing with base, merging, rebasing, resolving conflicts, or any recovery command.

Required evidence:
- `/Users/harshkashyap/.claude/skills/git-pushing/SKILL.md` has been read for the operation
- the operation follows `/git-pushing` routing; use `smart_commit.sh` only for single-commit cases
- when the change set has multiple logical units, commits were split per **Commit granularity** (not bundled into one commit)
- current repository, branch, remote, and intended PR branch are known
- working tree state has been inspected and unrelated dirty changes are not being overwritten
- local branch ownership and remote tracking relationship are safe
- branch freshness or compare data has been checked when updating an existing PR
- relevant focused verification is known or planned after code changes

Stop conditions:
- unrelated dirty changes would be touched
- local and remote history relationship is unsafe or unclear
- the operation would require destructive reset, branch deletion, or force-push without explicit approval
- conflict resolution requires product judgment or changes public behavior beyond the PR scope
- GitHub or Git permissions are insufficient
- `/git-pushing` has not been loaded for a commit, push, branch sync, merge, rebase, conflict, recovery, or force-with-lease decision
- for `gh issue create` and `gh pr create`, prefer `--body "..."` or `--body-file` over shell heredocs — heredoc invocations can hang with no output in agent shells; if stalled ~30s, kill and retry with a shorter body

### CI Gate

Use before claiming readiness, posting a maintainer nudge, marking `waiting-review`, or deciding no action remains.

Required evidence:
- `gh pr checks` or equivalent status data has been inspected when available
- required checks are passing, absent, or explicitly blocked for a recorded reason
- failing checks have been inspected before any code change
- pending checks and expected bot feedback have been given the wait cycles required by `pr_check.md`
- external, flaky, inaccessible, or permission-blocked failures are labeled as such instead of reported as local success

Stop conditions:
- required checks are failing or still pending
- CI details are inaccessible and readiness depends on them
- required maintainer-only labels are missing
- bot feedback likely has not finished arriving

### Memory Gate

Use before creating, updating, archiving, or deleting entries in `~/.oss-memory/README.md`.

Required evidence:
- selected project, PR, branch, and issue identifiers are known when available
- existing ledger entries have been checked so unrelated projects are preserved
- status value matches `references/oss_memory.md`
- `last_action`, `next_action`, and blocker notes reflect observed state, not guesses

Stop conditions:
- the selected project or PR is ambiguous
- an active entry would be deleted or archived without user intent or terminal PR state
- the update would store secrets, private messages, full diffs, large command output, or unrelated project data

## `complete` Mode (default)

Use this when the user runs bare `/oss`, asks for a full OSS loop, or wants end-to-end contribution from issue discovery through PR follow-up.

This mode orchestrates the other modes. Do not skip steps unless a blocker makes a step impossible.

### Step 0 — Read the Reference File (MANDATORY, BEFORE EVERYTHING)

Before issuing the first command, reading the first repo file, or asking the first question, the agent **MUST** read the matching reference file in full via the file-reading tool:

- Existing Issue Path → read `references/oss-complete-existing-issue.md` in full
- New Issue Path → read `references/oss-complete-new-issue.md` in full

Do not paraphrase. Do not skim. Do not rely on the SKILL.md summary. The reference file is the operating procedure; the SKILL.md is just routing. See **Reference Loading Gate** (Shared Rule 17) for the strict rules and stop conditions.

### Path Selection

`complete` mode has two operating paths. Pick ONE before doing anything else.

| Trigger | Path | Reference (read in full before Step 1) |
|---------|------|------------------------------------------|
| Bare `/oss`, `/oss --complete`, or complete-mode wording without `new` / `new feature` / `new issue` / `new work` | **Existing Issue Path** — find a fresh, unclaimed open issue, claim it, implement, and PR | `references/oss-complete-existing-issue.md` |
| `/oss --complete --new`, `/oss --complete new feature`, `/oss --complete new issue`, `/oss --complete new`, or phrasing like "find a new issue", "instead of hunting for previous issues", "create a new issue" | **New Issue Path** — scan for duplicates, identify valuable new work, file a fresh issue, implement, and PR | `references/oss-complete-new-issue.md` |

**Default = Existing Issue Path.** Existing work always takes priority over creating new issues. If the user explicitly types `new`, `new feature`, `new issue`, or `new work`, confirm intent with one focused question, then load the appropriate reference and follow its phases in order.

Both paths share these universal rules:
- The current Git repository is the **entire world**. Do not inspect or touch any other repository.
- If an existing PR is already on the current branch, update it — never create a duplicate PR.
- A repeated `/oss --complete` invocation when the existing PR is already current (zero behind base, no review feedback, no CI failures, no merge conflicts) is a **maintenance ping**, not a request for new unrelated work. Set up a cron self-reminder for the async CI / review wait, report state, and stop. Opening parallel unrelated PRs from the same fork in the same session is not the typical user pattern and would be artificial work, which this skill explicitly forbids.
- All maintainer-facing text goes through the Maintainer Voice Gate.
- All GitHub writes go through the Comment Gate.
- All Git operations go through `/git-pushing` and the Git Gate.

### Step 1: Detect repository and load references
- Identify the current repository from the working directory and Git remote.
- If the cwd is not a git repo, has no remote, or `gh` auth fails, stop and report the blocker. Ask the user for a repo path, clone URL, or issue URL before continuing.
- Read `CONTRIBUTING.md`, issue templates, and PR templates when they exist. Follow repo rules for branch naming, commit format, DCO/sign-off, tests, and review expectations.
- Detect fork workflow when direct push to upstream is unavailable:
  - `origin` should be the user's fork
  - `upstream` should be the source repository
  - branch from a fresh upstream base, push to `origin`, and open a PR from fork to upstream
- Read `references/senior_oss_principles.md`, `references/issue_discovery.md`, and `references/paranoid_maintainer_review.md`.
- If Git operations are needed, read `/Users/harshkashyap/.claude/skills/git-pushing/SKILL.md`.
- If deep reading is needed, read `/Users/harshkashyap/.claude/skills/reader/SKILL.md`.
- If maintainer-facing text will be posted, plan to run the maintainer prose pipeline on issue comments, PR descriptions, review replies, and nudges.
- If code, docs, comments, docstrings, commit messages, or PR prose will be written, plan to run the Code Cleanup Gate before maintainer review or handoff.

### Step 2: Find or create an issue

**Path A — claim a fresh open issue (preferred)**

1. Search open GitHub issues in the current repository with `gh`.
2. Prefer issues that are:
   - open
   - unassigned
   - not already claimed in comments
   - recently confirmed or reproducible
   - small enough for a focused PR
3. Read issue comments and look for claim language such as "I'll take this", "working on this", "on it", or an open linked PR from another contributor.
4. Skip issues that are assigned, already claimed, stale, blocked, duplicate, or too broad.
5. If one strong candidate exists, claim it with a short humanized comment before coding:
   - `I'd like to work on this. I'll open a PR shortly.`
   - Run the Maintainer Voice Gate and Comment Gate before posting the claim.
6. If multiple candidates exist, shortlist 2-5 and ask the user to choose.
7. If GitHub issue search fails or returns nothing useful, ask the user for an issue URL.

**Path B — discover and create an issue (fallback)**

Use only when Path A finds no suitable issue.

0. Before filing, search for an existing open issue or your own open PR on the same topic — including prior sessions (`~/.oss-memory`, `gh search issues`, `gh pr list --author @me`). If a match exists, resume that issue/PR instead of filing a duplicate.
1. Inspect the repository for a concrete bug, docs gap, test gap, or small improvement that can be verified locally.
2. Use `/reader` when the problem requires reading large files, directories, or long docs.
3. Verify the problem against current code or tests before filing.
4. Create a GitHub issue with a humanized title and body that states:
   - what is wrong or missing
   - how to reproduce or where it was found
   - expected behavior
   - proposed fix direction, if known
5. Comment on the new issue that you found the problem and are opening a PR for it.
6. Run the Maintainer Voice Gate and Comment Gate before creating the issue or posting the follow-up comment.

Do not create speculative issues. Do not claim issues already owned by someone else.

### Step 3: Implement the contribution
- Follow `contribute` mode steps 3-6 for repository scan, implementation, verification, and maintainer pre-check.
- If the task is a new feature request, first run the New Feature Flow from `contribute` mode.
- Keep the patch scoped to the selected or created issue.
- Use a descriptive branch name such as `fix/<area>-<short-topic>` or `feat/<area>-<short-topic>`.
- Use `/git-pushing` for branch creation, commits, sync, push, and PR operations.
- Run the Git Gate before branch creation, commits, syncs, pushes, or conflict resolution.
- Run the Code Cleanup Gate after code or prose edits and before maintainer pre-check.
- Prefer multiple logical commits per **Commit granularity** when the patch spans distinct units.
- Use `smart_commit.sh` only when the entire patch is one atomic commit; otherwise stage and commit per unit, then push once.

### Step 4: Open the PR and link the issue
- Push the branch and open a PR with a humanized description.
- Reference the issue number in the PR body.
- Comment on the issue with the PR link after the PR exists:
  - `Opened PR #<number> for this.`
- Run the Git Gate before pushing and the Maintainer Voice Gate plus Comment Gate before creating the PR or issue comment.
- Run the maintainer prose pipeline on all posted maintainer-facing text.

### Step 5: Review before handoff
- Run `review` mode on the PR diff.
- Run the Code Cleanup Gate before review if code, docs, comments, docstrings, commit messages, or PR prose changed.
- Fix must-fix findings before continuing.
- Re-run focused verification after review fixes.

### Step 6: Save tracking state
- Run `save` mode for the current project.
- Record repo, branch, PR URL, issue URL, short commit SHAs, status, and next action.

### Step 7: Check only this PR
- Run `check` mode for the current project or PR only, not unrelated tracked work.
- Follow `references/pr_check.md`, including the CI/bot wait strategy.
- Run the CI Gate before treating the PR as ready and the Memory Gate before recording check state.
- Sync the branch with the latest base if it is behind.
- Resolve straightforward conflicts when needed.
- If CI or bots are still running, wait and re-check using the polling rules in `references/pr_check.md`.
- If required CI labels are missing and only maintainers can add them, post a short humanized label request comment.
- Handle CodeRabbit, daosubot, maintainer, and reviewer feedback.
- Run the Maintainer Voice Gate and Comment Gate before label requests or thread replies.
- Reply on threads after fixes are pushed.

### Step 8: Nudge maintainers when ready (optional)
- This step is optional. Skip if `last_nudge_at` in `~/.oss-memory` is the same calendar day as the current run.
- When CI is passing or absent, bots are quiet, branch is current (`behind_by: 0`), and no unresolved feedback remains, post one nudge on the PR or issue.
- **Complete-mode default** (use only in this step, not in `/oss check`):
  - `Hey, this PR is ready for review when you have a chance. Happy to adjust if anything needs changing.`
- Do not use check-mode wording (`Okay, please review it.`) here.
- Run the CI Gate, Maintainer Voice Gate (full prose pipeline), and Comment Gate before posting.
- Record `last_nudge_at` in `~/.oss-memory` after posting.

### Step 9: Cleanup when appropriate
- Run `cleanup` mode only if the PR is merged, closed without merge, rejected, superseded, or otherwise ready for archival.
- Run the Memory Gate before archiving or deleting any tracked entry.
- Do not archive active open PRs during the same run unless the user asked.

### Step 10: Report back to the user

After maintainer-facing work is done, give the user a plain summary separate from the maintainer nudge:

```text
OSS run complete.

Issue: <url>
PR: <url>
Branch: <name>
Status: <open/waiting-review/needs-action/blocked>

What I did:
- <claimed issue / filed issue / implemented fix / opened PR / synced branch / fixed bot feedback / nudged maintainers>

CI and bots:
- <passing/pending/failing + short summary>

What you can do next:
- <wait for maintainer review / provide issue URL / fix auth / review failing check>
```

### Step 11: Maintainer-facing final response format

```text
Complete OSS flow finished.

Repository:
- <owner/repo>

Issue:
- <chosen or created issue URL>
- Selection reason: <fresh unclaimed issue / discovered and filed>

Branch:
- <branch name>

PR:
- <PR URL>

What changed:
- <focused change 1>
- <focused change 2>

Review:
- Verdict: <approve/request changes>
- Must-fix items addressed: <list or none>

Saved:
- <what was written to ~/.oss-memory>

Check status:
- CI: <passing/failing/pending>
- Bot feedback: <none/summary>
- Maintainer feedback: <none/summary>
- Branch: <up to date/behind/updated>

Actions taken:
- <issue claimed/created, PR opened, comments posted, fixes pushed, nudges, cleanup>

Next:
- <wait for review / fix remaining feedback / cleanup later>
```

## `contribute` Mode

Use this when the user wants to make an open-source contribution or asks for issues to work on.

### Step 0 — Read the Reference File (MANDATORY, BEFORE EVERYTHING)

Before issuing the first command, reading the first repo file, or asking the first question, the agent **MUST** read the matching reference file(s) in full via the file-reading tool:

- `references/issue_discovery.md` (always)
- `references/senior_oss_principles.md` (always)
- `references/paranoid_maintainer_review.md` (always — used in Step 6 pre-check)

See **Reference Loading Gate** (Shared Rule 17) for the strict rules and stop conditions.

### Step 1: Task framing
- Restate requested behavior in one paragraph.
- List acceptance criteria and constraints.
- Confirm whether tests/docs are expected from repo norms.

### Step 2: Issue discovery
- Read `references/issue_discovery.md`.
- Read `CONTRIBUTING.md` and repo templates when present.
- Inspect open issues for the current repository before implementation.
- If the user gave a broad request, shortlist actionable issues and ask which one to pursue.
- If the user gave a specific task, look for matching issues and link the contribution to the best match when appropriate.

### Step 2a: New Feature Flow
Use this when the user asks to implement a new feature, add functionality, or design a new capability.

1. Read `/Users/harshkashyap/.claude/skills/reader/SKILL.md`.
2. Use `/reader` on the project, relevant docs, nearby code, open issue/PR context, and contributor guidance before proposing implementation.
3. Read `/Users/harshkashyap/.claude/skills/brainstorm/SKILL.md`.
4. Use `/brainstorm` to decide whether the feature belongs in the project, the smallest useful scope, acceptance criteria, edge cases, and test expectations.
5. Do not implement until the brainstorm design is approved or the user explicitly tells you to skip questions and build the safest narrow version.

### Step 3: Repository scan
- Read the most relevant files first.
- Identify established patterns to reuse.
- Decide smallest viable change set.

### Step 4: Implementation
- Apply minimal edits that satisfy acceptance criteria.
- Reuse existing utilities and abstractions where possible.
- Avoid introducing new dependencies unless clearly justified.
- When the patch has distinct units, commit each unit separately before pushing (see **Commit granularity**).

### Step 5: Verification
- Run focused tests/lint/build commands appropriate to touched code.
- Capture failures and fix root cause when in scope.
- Run the Code Cleanup Gate after implementation changes and before maintainer pre-check.
- Run the Git Gate before committing or pushing verification fixes.

### Step 6: Maintainer pre-check
- Run the paranoid maintainer checklist from:
  - `references/paranoid_maintainer_review.md`
- If any "must-fix" finding appears, revise before final response.

### Step 7: Final response format

```text
Contribution complete.

What changed:
- <focused change 1>
- <focused change 2>

Issue context:
- <linked issue or "No matching issue found">

Why this belongs:
- <consistency and scope rationale>

Verification:
- <command + result>
- <command + result>

Paranoid maintainer review:
- Style consistency: pass/fail
- Scope discipline: pass/fail
- Overengineering risk: low/med/high
- Merge readiness: approve/request changes
```

## `review` Mode

Use this when user asks for review, hardening, or maintainer-quality assessment.

### Step 0 — Read the Reference File (MANDATORY, BEFORE EVERYTHING)

Before issuing the first command, reading the first repo file, or asking the first question, the agent **MUST** read `references/paranoid_maintainer_review.md` and `references/senior_oss_principles.md` in full via the file-reading tool. See **Reference Loading Gate** (Shared Rule 17) for the strict rules and stop conditions.

### Step 1: Gather review context
- Inspect changed files and nearby baseline files.
- Understand task intent and expected scope.

### Step 2: Run paranoid review
- Apply every section in:
  - `references/paranoid_maintainer_review.md`

### Step 3: Report findings
Group findings into:
- **Must fix**: correctness, maintainability, major consistency breaks
- **Should fix**: quality improvements with clear value
- **Optional**: polish only when cheap and low risk

### Step 4: If user asked "review and update"
- Fix must-fix items first.
- Run the Code Cleanup Gate after applying review fixes.
- Re-run focused verification.
- Re-run paranoid review and report delta.

### Step 5: Final response format

```text
Maintainer review complete.

Verdict:
- Approve / Request changes

Must fix:
- <item>

Should fix:
- <item>

Optional:
- <item>

If updated:
- Applied fixes: <list>
- Re-check result: <improved/no change>
```

## `save` Mode

Use this when the user says `/oss save`, asks to track current work, or wants to remember a PR or commit.

### Step 0 — Read the Reference File (MANDATORY, BEFORE EVERYTHING)

Before issuing the first command or writing to `~/.oss-memory/README.md`, the agent **MUST** read `references/oss_memory.md` in full via the file-reading tool. See **Reference Loading Gate** (Shared Rule 17) for the strict rules and stop conditions.

### Step 1: Load memory rules
- Read `references/oss_memory.md`.

### Step 2: Inspect current work
- Identify the project name from the repo directory or remote, e.g. `langchain`.
- Inspect current branch, upstream tracking branch, recent commits, working tree status, and any associated PR.
- Record linked issue context when available.
- Run the Memory Gate before writing the ledger.

### Step 3: Update `~/.oss-memory/README.md`
- Create the hidden memory folder and README ledger if they do not exist.
- Add or update the project entry without removing unrelated projects.
- Store only useful tracking metadata, not secrets, diffs, or large generated output.

### Step 4: Final response format

```text
OSS work saved.

Project:
- <project name>

Tracked:
- PR: <url or none>
- Branch: <branch>
- Commits: <short SHAs>
- Issue: <url or none>
```

## `check` Mode

Use this when the user says `/oss check`, asks for PR status, maintainer updates, comments, CI, or whether more work is needed.

### Step 0 — Read the Reference File (MANDATORY, BEFORE EVERYTHING)

Before issuing the first command, reading the first repo file, or asking the first question, the agent **MUST** read the matching reference file in full via the file-reading tool:

- Default `/oss check` → read `references/pr_check.md` in full
- `/oss check all`, `/oss --check all`, or any deep/comprehensive cross-repo check → read `references/oss-check-all.md` in full
- Also read `references/oss_memory.md` in full when the check will read or write the memory ledger

Do not paraphrase. Do not skim. The reference file is the operating procedure. See **Reference Loading Gate** (Shared Rule 17) for the strict rules and stop conditions.

### Step 1: Load check rules
- Read `references/oss_memory.md`.
- Read `references/pr_check.md` (or `references/oss-check-all.md` for deep checks — see Step 0 above).
- If the check may require committing, pushing, branch sync, merge, rebase, conflict handling, or recovery, read and follow `/Users/harshkashyap/.claude/skills/git-pushing/SKILL.md` before running Git commands.
- Treat the loaded reference file as the operating flow for the whole check. Do not stop at reporting status when there is clear safe follow-up work to do.
- Apply the Action Safety Gate before every GitHub write, Git state change, CI readiness decision, or memory update.

### Step 2: Select tracked work
- `/oss check all` checks every active entry in `~/.oss-memory/README.md` **and** every open PR from `gh pr list --author @me` for each repo in scope.
- `/oss check <project>` checks only the matching project entry **and** all open PRs for that repo. **Always use deep check mode** for project-scoped checks.
- If no project is specified and the current repo is tracked, check that project with deep check mode.
- If the user asks for a deep/comprehensive check or says comments were missed, enable **Deep check mode** explicitly and re-run §2b on every open PR.

### Step 3: Inspect PR state
- Use `gh` to inspect PR state, draft status, author association, reviews, review comments, issue comments, CI checks, mergeability, branch freshness, commits since last check, and linked issue state.
- **Mandatory per PR** (do not skip for speed): `compare` API (`behind_by`/`ahead_by`), GraphQL unresolved review threads, **§2b tail audit**, **§2d review-thread protocol** (per-thread `in_reply_to` replies + resolve), linked-issue comment scan (§2a), **§2c visual evidence** when screenshot/video/authenticity is in play, latest CodeRabbit/bot summary for actionable items, `gh pr checks` (poll per CI wait strategy when any job is pending).
- Always verify branch freshness with compare data, not only the PR page banner or `mergeStateStatus`. For GitHub, compare the base branch against `headRepositoryOwner:headRefName` and record `behind_by`/`ahead_by` when available.
- Run the CI Gate before classifying the PR as ready and the Comment Gate before posting replies or nudges.
- Separate maintainers, bots, and community commenters. Maintainer feedback has priority over bot feedback. Concrete bot feedback has priority over waiting-review nudges.
- Treat CodeRabbit, daosubot, reviewdog, Copilot, pre-commit, CI bots, and similar automation as actionable only when they point to a specific code, test, lint, type, docs, or CI issue.
- Check unresolved review threads, not only top-level issue comments. Do not miss line comments on outdated or collapsed review threads. A later PR-timeline comment that mentions a reviewer does **not** clear a line thread unless the reply is `in_reply_to` that thread (see `pr_check.md` §2d).

### Step 4: Act on feedback
- If a maintainer or reviewer requests changes, read the affected code, fix clear in-scope items, run focused verification, push, then reply **in the review thread** for line comments (§2d). Use PR timeline or linked-issue comments only when the feedback was not on a line thread.
- When multiple feedback items are fixed on the same PR, prefer one commit per distinct theme or thread (see **Commit granularity**), then push once.
- If CodeRabbit, daosubot, or another bot reports a concrete issue, verify the issue against the code before editing. Fix true positives that are in scope. Reply only when the fix is pushed or when the bot finding is a false positive with a short technical reason.
- If CI fails, inspect the failing job logs before changing code. Fix in-scope failures, run the closest local verification, and push when the workflow permits PR maintenance.
- If the branch is behind, out of date, conflicted, or missing recent base commits, treat that as a mandatory check action item. Use the git-pushing skill, update the PR branch from the latest base when safe, resolve straightforward conflicts, run focused verification, and push the updated branch. Never use destructive reset, branch deletion, or force-push without explicit approval.
- Do not post review nudges or mark a PR `waiting-review` until branch freshness has been verified as current (`behind_by: 0`) or a clear blocker has been recorded in `~/.oss-memory/README.md`.
- Run the Code Cleanup Gate after any code, docs, comments, docstrings, commit message, or PR prose fix.
- Run the Maintainer Voice Gate and Comment Gate before replying to maintainers, reviewers, or bots.
- Run the Git Gate before code fixes, branch updates, commits, pushes, or conflict resolution.

### Step 5: Nudge when no action is needed
- Post a nudge only when `references/pr_check.md` §7 timing rules allow it.
- **Check-mode default** (use only in `/oss check`, not in complete Step 8):
  - `Okay, please review it.`
- Requires 7 days since last maintainer activity and `last_nudge_at` empty or at least 14 days old, unless the user explicitly asked to nudge now.
- Skip if `last_nudge_at` is the same calendar day unless the user explicitly asked to nudge now.
- Do not use complete-mode wording (`Hey, this PR is ready...`) unless the user explicitly asks for it.
- Do not nudge draft PRs, failing PRs, out-of-date branches, PRs with unresolved feedback, or PRs that were nudged recently.
- Run the CI Gate, Maintainer Voice Gate (full prose pipeline), and Comment Gate before nudging.

### Step 6: Update tracking memory
- Update `~/.oss-memory/README.md` after every checked PR with observed status, last checked time, actions taken, last nudge time when a nudge was posted, current short commits when available, and the next action.
- Run the Memory Gate before writing the ledger.
- Mark entries `needs-action` when feedback, CI, conflicts, or unsafe branch state still require work.
- Mark entries `waiting-review` when the PR is ready and no action remains.
- Mark entries `blocked` when auth, permissions, missing local repo, unclear product judgment, or unsafe local state prevents safe action.

### Step 7: Final response format

For a single PR or shallow check, use:

```text
OSS check complete.
...
```

For `/oss check all`, `/oss check <project>`, or **Deep check mode**, use the per-repository summary in `references/pr_check.md` **Final Report** (mandatory table + blockers). Shallow status-only output is not enough when deep-check triggers apply.

## `cleanup` Mode

Use this when the user says `/oss cleanup`, asks to remove stale tracking, or says a PR was rejected, denied, closed, or no longer relevant.

### Step 0 — Read the Reference File (MANDATORY, BEFORE EVERYTHING)

Before issuing the first command or modifying `~/.oss-memory/README.md`, the agent **MUST** read `references/oss_memory.md` in full via the file-reading tool. See **Reference Loading Gate** (Shared Rule 17) for the strict rules and stop conditions.

### Step 1: Load memory rules
- Read `references/oss_memory.md`.

### Step 2: Identify cleanup candidates
- Select closed, merged, rejected, abandoned, duplicate, superseded, or user-dismissed entries.
- Do not remove active entries unless the user explicitly asks.

### Step 3: Archive or delete
- Prefer archiving completed or rejected work so the history remains searchable.
- Delete only entries that are clearly noise or that the user explicitly wants forgotten.
- Run the Memory Gate before archiving or deleting entries.

### Step 4: Final response format

```text
OSS cleanup complete.

Removed or archived:
- <project / PR / reason>

Remaining active work:
- <count and short list>
```

## Cleanup Passes

Before finalizing prose-heavy outputs:

- **Code and local docs:** run `/clean-slop` on code comments, docstrings, docs, and commit messages.
- **GitHub maintainer text:** run the maintainer prose pipeline (clean-slop → voice profile Formal → humanizer `--code`).

Use cleanup only where it improves readability; do not rewrite technical intent.

## References

- `references/senior_oss_principles.md`
- `references/paranoid_maintainer_review.md`
- `references/issue_discovery.md`
- `references/oss_memory.md`
- `references/pr_check.md`
- `references/oss-complete-existing-issue.md` — **Default complete-mode path. Find an existing open issue, claim it, implement, and PR. Loaded by `/oss`, bare `/oss --complete`, or any complete-mode wording without `new` / `new feature` / `new issue` / `new work`.**
- `references/oss-complete-new-issue.md` — **New-issue complete-mode path. Scan for duplicates, identify valuable new work, file a fresh issue, implement, and PR. Loaded by `/oss --complete --new`, `/oss --complete new feature`, `/oss --complete new issue`, `/oss --complete new`, or phrasing like "find a new issue", "instead of hunting for previous issues".**

Always read the senior principles and paranoid review references before running large contribution/review tasks. Read the mode-specific references before using `complete`, `contribute`, `save`, `check`, or `cleanup`.

**Path routing for `complete` mode:**
- No `new` keyword → `references/oss-complete-existing-issue.md`
- `new` / `new feature` / `new issue` / `new work` keyword → `references/oss-complete-new-issue.md`
