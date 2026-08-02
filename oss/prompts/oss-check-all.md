# OSS Deep Check — All Repositories

Use this prompt for a full PR maintenance pass across every tracked repository.

```text
/oss --check all
```

---

## Purpose

Run **Deep check mode** for every repository in `~/.oss-memory` and every repo with open PRs from `gh pr list --author @me`.

The goal is to keep every open PR moving: audit all comments (including follow-ups), fix clear feedback, sync branches, pass CI, reply in the correct thread, and clean up merged work.

**Do not trust prior `waiting-review` status in memory.** Re-fetch every conversation this run.

---

## Required skills

### `/git-pushing`

Read and follow `~/.claude/skills/git-pushing/SKILL.md` before any Git operation:

- commits, pushes, branch setup
- branch sync with base (`merge`, `rebase`, `gh pr update-branch`)
- conflict resolution on PR branches
- fork workflow (`origin` = fork, `upstream` = source)
- branch cleanup after merge/close
- recovery (`reflog`, `--force-with-lease`)

Always inspect first:

```bash
git status
git branch --show-current
git remote -v
```

Safety defaults:

- Prefer `--force-with-lease` over `--force`
- Never `reset --hard`, branch deletion, or force-push without explicit approval
- Do not use `smart_commit.sh` when multiple logical fix commits are intended — stage per unit manually
- If `gh pr update-branch` fails on conflicts, resolve locally on the PR branch/worktree and push

### `/humanizer` (maintainer-facing comments)

Before posting any GitHub comment (review reply, issue reply, nudge, label request):

1. Draft the text
2. Run `/clean-slop` on the draft
3. Read voice profile **Formal** section: `~/Documents/Voice_Profile/voice-profile.md`
4. Run `/humanizer --code` on the draft
5. Post only when the text is direct, specific, and free of AI patterns

Never mention Cursor, Claude, Codex, or AI/tool provenance in maintainer-facing text.

---

## Non-negotiable rule

**You may not mark a PR as checked until you have audited all three comment surfaces:**

| Surface | API / command |
|---------|---------------|
| PR timeline | `gh api repos/<owner>/<repo>/issues/<pr>/comments --paginate` |
| Line review threads | GraphQL `reviewThreads` + `gh api repos/.../pulls/<pr>/comments` grouped by `in_reply_to` |
| Linked issue | `gh issue view <n> --json comments` when `issue_url` exists — PR APIs do **not** include linked-issue comments |

A bulk PR comment, branch sync, or CI pass does **not** clear line threads or unanswered maintainer follow-ups.

---

## Per-repository workflow

Run these steps **in order** for each repository.

### Step 1 — Preamble

1. Archive merged/closed PRs from `~/.oss-memory` active entries
2. List all open PRs (ledger alone is not enough):

   ```bash
   gh pr list --repo <owner>/<repo> --author @me --state open --json number,title,headRefName,url
   ```

3. List recently merged/closed PRs for branch cleanup:

   ```bash
   gh pr list --repo <owner>/<repo> --author @me --state merged --limit 30
   gh pr list --repo <owner>/<repo> --author @me --state closed --limit 20
   ```

### Step 2 — Mandatory per-PR checklist

Complete **all 10 steps** before moving to the next PR. None are optional for speed.

| # | Step | Required action |
|---|------|-----------------|
| 1 | Branch freshness | `gh api repos/<owner>/<repo>/compare/<base>...<headOwner>:<headBranch>` → record `behind_by`, `ahead_by` |
| 2 | Review threads | GraphQL `reviewThreads` — inspect each thread; if GraphQL fails, group `pulls/<pr>/comments` by thread root |
| 3 | Human tail audit | §2b below — mandatory |
| 4 | Review-thread replies | §2d below — mandatory |
| 5 | Linked issue scan | §2a below — when `issue_url` exists |
| 6 | Visual evidence | §2c below — when screenshot/video/demo/authenticity requested |
| 7 | Bot scan | CodeRabbit, Dosu, Dependabot, reviewdog, CI bots — verify concrete findings against code |
| 8 | CI | `gh pr checks <pr>` — poll 2–5 min, up to 30 min or 8 cycles if pending |
| 9 | Sync if behind | `behind_by > 0` → update via `/git-pushing`; resolve conflicts locally if `gh pr update-branch` fails |
| 10 | Act + ledger | Fix, commit per theme, push, reply in correct thread, update `~/.oss-memory` |

#### Per-PR mini-audit (required before leaving the PR)

```text
PR #N — <title>
- behind_by: X
- Unresolved threads: N (list paths/lines)
- Human comments since my last reply:
  - @user (date): "<summary>" → resolved / needs-action / replied in-thread
- Linked issue unreplied: yes/no
- Bot actionable: list or none
- CI: pass/fail/pending
- Action taken: ...
```

#### Stop conditions — PR is checked only when:

- `behind_by` verified (0 or blocker recorded with reason)
- GraphQL unresolved threads read (0 or replied/fixed per §2d)
- §2b tail audit done — each maintainer comment listed as resolved or acted on
- §2d done — every line thread has in-thread contributor reply after maintainer message, or thread resolved
- §2c satisfied or blocker recorded when visual evidence was requested
- Linked issue scan done when `issue_url` exists
- CI inspected (pass/fail/pending with poll count if stopped early)
- Human/bot actionable items fixed or explicitly deferred with reason

---

## §2b — Human tail audit

Run on **every** open PR. Branch sync alone does not clear human feedback.

1. Paginate full PR conversation:
   - `gh api repos/<owner>/<repo>/issues/<pr>/comments --paginate`
   - `gh api repos/<owner>/<repo>/pulls/<pr>/comments`
   - GraphQL `reviewThreads`
2. Exclude bots (coderabbitai, dependabot, github-actions, CLAassistant, etc.) and your own login
3. Find your **latest reply time** on the PR timeline AND on the linked issue (if tracked)
4. Flag **unresolved** every maintainer/reviewer comment **after** that time that:
   - asks a question or requests action (CLA, video, screenshot, design change, re-run CI)
   - challenges evidence ("doesn't look like the app", "are you sure you ran locally")
   - is part of `CHANGES_REQUESTED` with a concrete ask
   - is a **follow-up** to an earlier thread you partially answered (e.g. asked for video, you only posted a photo → still open)
5. **Partial replies do not resolve the ask.** Read the full thread, not just the last message

**Forbidden:** marking `waiting-review` while any flagged human comment remains unanswered.

---

## §2d — Review-thread reply protocol

For **each** line review thread (resolved or not):

1. Read the full thread chronologically — every message, including follow-ups after your last reply
2. If a maintainer/reviewer left the last substantive message and you have not replied **in that thread** (`in_reply_to` the thread comment), it is **unresolved**
3. A PR-timeline comment that @-mentions the reviewer does **not** clear a line thread. Reply via `pulls/<pr>/comments` with `in_reply_to`
4. After pushing a fix: draft in-thread reply → `/humanizer --code` → post → resolve thread when appropriate
5. Check **outdated/collapsed** threads — the PR page often hides these; GraphQL/API is required

If GraphQL fails, fall back to grouping `pulls/<pr>/comments --paginate` by thread root (`in_reply_to_id` or comment `id`). Report the GraphQL error; do not skip line threads.

---

## §2a — Linked issue comments

When `issue_url` is tracked in `~/.oss-memory`:

1. List linked-issue comments in chronological order
2. Find your last issue comment (usually "Opened PR #…" or a prior reply)
3. Flag any later comment from someone else that:
   - references the PR or fix by number/name, or
   - adds scope, severity, follow-up, or test ideas, or
   - is longer than a short +1 with no substance
4. If flagged and no contributor reply exists after it: draft reply → `/humanizer --code` → post on the **linked issue** (not only the PR)

---

## §2c — Visual evidence gate

When a maintainer requests video, screenshot, screen recording, or questions whether visuals show the real app:

1. Capture from the **running product** (local dev server, docker, or repo-documented setup) — not mock HTML or synthetic component pages
2. Include real UI chrome (nav, sidebar, branding) relevant to the change
3. Replace bad assets in the PR description and/or post a PR comment with the new URL
4. If local run is blocked, record the blocker — do not mark the visual ask resolved with a fake demo

---

## Act on feedback

Priority order: **maintainer/reviewer → bots → branch/CI**.

### Maintainer and reviewer comments

1. Read affected code and nearby patterns before editing
2. Make the smallest in-scope change that satisfies the ask
3. Run focused verification for touched files
4. Commit per theme via `/git-pushing` — one commit per distinct feedback thread when feasible
5. Push once after all fix commits are ready
6. Reply after fix is visible:
   - Line comment → **in-thread** (§2d) + `/humanizer --code`
   - Issue-only feedback → linked issue + `/humanizer --code`
   - General PR feedback → PR timeline + `/humanizer --code`

Example reply after fix:

```text
Fixed in <short-sha>. Updated <area> and ran <verification>.
```

### Bot feedback (CodeRabbit, Dosu, Dependabot, reviewdog, CI bots)

1. Treat as actionable only when pointing to a concrete code, test, lint, type, docs, or CI issue
2. Verify each finding against the code — do not apply blindly
3. Fix true positives in scope; one commit per distinct finding when feasible
4. For false positives, reply only if blocking review:

   ```text
   Checked this — existing behavior is intentional because <reason>, left unchanged.
   ```

### CI failures

1. Inspect failing job logs before changing code
2. Fix in-scope PR-caused failures; run closest local verification
3. Poll pending checks: re-check every 2–5 min, stop after 30 min or 8 cycles
4. Wait through at least 2 re-check cycles before treating bot feedback as absent
5. If required CI labels are maintainer-only, draft label request → `/humanizer --code` → post

### Branch sync

1. Treat `behind_by > 0`, stale-base banner, or diverged status as mandatory action
2. Prefer `gh pr update-branch <pr-url>`; fall back to local merge/rebase via `/git-pushing`
3. Resolve straightforward conflicts on the PR branch; re-run compare check
4. Do not nudge or mark `waiting-review` until `behind_by: 0` or blocker is recorded

---

## Branch cleanup

After all open PRs are checked:

1. Collect `headRefName` from merged/closed PR lists
2. Delete matching branches on fork remote (skip branches tied to open PRs):

   ```bash
   gh api -X DELETE repos/<fork>/git/refs/heads/<branch>
   ```

3. Local cleanup via `/git-pushing`:

   ```bash
   git fetch origin --prune
   git branch -D <branch>
   ```

4. Do not delete branches for open PRs or branches with unsafe/local-only work

Do not close open PRs as stale unless the user explicitly asks or a maintainer marked them duplicate/superseded.

---

## Follow-up nudges

Post only when **all** readiness gates pass:

- PR is open and not draft
- CI passing or no required checks
- `behind_by: 0` (verified via compare API)
- No unresolved maintainer/reviewer feedback (§2b clear)
- No unresolved line threads (§2d clear)
- No unresolved concrete bot feedback
- No open visual evidence request (§2c)

Timing (check mode):

- 7 days since last maintainer activity
- `last_nudge_at` empty or ≥ 14 days old
- Skip if nudged same calendar day unless user asked now

Default check-mode nudge (draft → `/humanizer --code` → post):

```text
Okay, please review it.
```

---

## Forbidden shortcuts

| Do not | Why |
|--------|-----|
| Trust `~/.oss-memory` status without re-running §2b/§2d | Stale memory hides unanswered comments |
| Trust `mergeStateStatus: CLEAN` without compare `behind_by` | Page can look clean while branch is behind |
| Skip linked-issue reads because PR timeline is quiet | Issue comments are a separate API |
| Skip GraphQL because PR page shows no open conversations | Collapsed/outdated threads are hidden |
| Treat branch sync as answering maintainer comments | Sync ≠ reply |
| Post PR-timeline comment instead of in-thread reply for line comments | Timeline ≠ `in_reply_to` thread |
| Mark line thread resolved before pushing fix and in-thread reply | Premature resolution |
| Report "all branches current" without per-PR `behind_by` | Batch assumptions skip stale PRs |
| Stop at "update-branch failed (conflicts)" without local resolution | Conflicts are actionable |
| Post GitHub comments without `/humanizer --code` | Maintainer voice gate |
| Run Git commits/pushes/sync without `/git-pushing` | Git safety gate |
| Finish with status-only summary | Deep check requires per-PR evidence |

---

## Final report (mandatory)

Deep check is **not complete** without the per-PR table and blockers section.

### Per-repository summary

```text
## OSS check complete — <owner>/<repo>

| Metric | Result |
|--------|--------|
| PRs checked | N open (+ M archived this run) |
| Human comments addressed | count + PR numbers |
| Bot comments resolved | count + PR numbers |
| Branches updated | count + PR numbers (note conflicts resolved locally) |
| Branches/PRs cleaned up | remote/local branch names deleted |
| Follow-up comments posted | count or "skipped — <reason>" |
| CI | per-PR notes; pending jobs with poll count if stopped early |
```

### Per-PR table (every open PR — required)

| PR | Title | behind_by | Threads | Human (since my last reply) | Bot | CI | Action taken |
|----|-------|-----------|---------|------------------------------|-----|-----|--------------|

**Human column rules:**

- List each maintainer/reviewer comment since your last reply, with resolution status
- Write `none` only after running §2b — never from assumption

### Remaining blockers

| Blocker | PRs | Notes |
|---------|-----|-------|
| ... | ... | ... |

---

## Quick invocation (copy-paste)

```text
/oss --check all — deep check, no shortcuts.

Skills: /git-pushing for all git ops; /humanizer --code (after clean-slop + Formal voice) for every GitHub comment.

For every repo: gh pr list --author @me (not memory alone).
For every open PR before moving on: compare behind_by → GraphQL threads → §2b tail audit → §2d in-thread replies → linked issue → bots → CI → sync/fix via git-pushing → reply via humanizer.

Do not mark checked until §2b/§2d clear. End with per-repo summary + per-PR human-comment table.
```

---

## References

- OSS skill: `~/.claude/skills/oss/SKILL.md`
- PR check workflow: `~/.claude/skills/oss/references/pr_check.md`
- Git playbook: `~/.claude/skills/git-pushing/SKILL.md`
- Humanizer: `~/.claude/skills/humanizer/SKILL.md`
- Voice profile: `~/Documents/Voice_Profile/voice-profile.md`
