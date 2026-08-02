# PR Check Workflow

Use this reference for `/oss check` and the check phase of `/oss` complete mode. The goal is to keep tracked OSS PRs moving: inspect the PR, fix clear feedback, reply where a reply is owed, keep CI and branch state healthy, and nudge maintainers only when the PR is ready and quiet.

## Inputs

- `~/.oss-memory` active entries
- current repository, when the user runs from a repo
- GitHub state from `gh`
- local branch state when the tracked repo path is available

Use `gh` for GitHub reads and writes. If authentication is missing or permissions fail, stop that action, mark the entry `blocked`, and tell the user what could not be checked.

If the check needs commits, pushes, branch setup, branch sync, merge, rebase, conflict handling, recovery, or force-with-lease decisions, read and follow `/Users/harshkashyap/.claude/skills/git-pushing/SKILL.md` before running those Git commands.

For maintainer-facing replies and nudges, run the maintainer prose pipeline from `SKILL.md` Maintainer Voice Gate: `/clean-slop` → voice profile **Formal** section → `/humanizer --code`.

## Deep check mode (mandatory when triggered)

**Triggers:** user says "deep check", "very deep check", "check every PR", "for every repository", "comments were missed", "people commented", bundles a multi-item checklist (human comments, bot fixes, branch sync, branch cleanup, CI, per-repo summary), or runs `/oss check all` / `/oss check <project>`.

**Default:** `/oss check <project>` uses deep check mode even when the user does not say "deep". Re-fetch every PR conversation; never trust a prior `waiting-review` entry in `~/.oss-memory`.

**Do not** finish with a status-only summary when deep-check triggers apply. Run every step below for **each** open PR in scope before reporting done.

### Repo-level preamble (once per repository)

1. Archive merged/closed PRs from `~/.oss-memory` active entries.
2. List all open PRs: `gh pr list --repo <owner>/<repo> --author @me --state open --json number,title,headRefName,url`. The ledger alone is not enough.
3. List recently merged/closed PRs for branch cleanup: `gh pr list --repo <owner>/<repo> --author @me --state merged --limit 30` and `--state closed --limit 20`.

### Mandatory per-PR checklist (every open PR)

Run all of these. None are optional for speed.

| # | Check | Required command / action |
|---|--------|---------------------------|
| 1 | Branch freshness | `gh api repos/<owner>/<repo>/compare/<base>...<headOwner>:<headBranch>` → record `behind_by`, `ahead_by` |
| 2 | Unresolved review threads | GraphQL `reviewThreads` → count unresolved; inspect each; run §2d per thread |
| 3 | Human tail audit | §2b — paginate PR timeline + line comments; per-thread tail, not PR-wide last comment only |
| 4 | Linked issue comments | §2a — separate from PR timeline |
| 5 | Visual evidence | §2c when screenshot/video/demo requested or authenticity challenged |
| 6 | Bot actionable scan | Latest CodeRabbit/daosubot summary; verify concrete findings against code |
| 7 | CI | `gh pr checks <pr>`; poll per **CI and bot wait strategy** if any job pending |
| 8 | Sync if behind | `behind_by > 0` → update branch; if `gh pr update-branch` fails on conflicts → local merge/rebase on PR branch/worktree, resolve, push |
| 9 | Act on feedback | Fix in-scope items, commit per granularity, push, **in-thread reply** (§2d), resolve thread when done |
| 10 | Ledger | Update `~/.oss-memory` for this PR |

**Stop conditions for marking a PR checked:**
- `behind_by` verified (0 or blocker recorded with reason)
- GraphQL unresolved threads read (0 or replied/fixed per §2d)
- §2b tail audit done — each maintainer comment listed as resolved or acted on
- §2d done — every line thread has in-thread contributor reply after maintainer message, or thread resolved
- §2c satisfied or blocker recorded when visual evidence was requested
- Linked issue scan done when `issue_url` exists
- CI inspected (pass/fail/pending with poll count if stopped early)
- Human/bot actionable items fixed or explicitly deferred with reason

**Forbidden shortcuts:**
- Do not trust `mergeStateStatus: CLEAN` without compare data.
- Do not trust `~/.oss-memory` status (`waiting-review`, `no unresolved threads`) without re-running §2b this run.
- Do not skip linked-issue reads because PR comments look quiet.
- Do not skip GraphQL because the PR page shows no open conversations.
- Do not treat branch sync as answering maintainer PR comments.
- Do not treat a bulk PR-timeline status comment (or mentioning a reviewer by name on the timeline) as answering a **line review thread**. Timeline ≠ `pulls/<pr>/comments` with `in_reply_to`.
- Do not mark a line thread resolved before pushing the fix and posting the in-thread reply.
- Do not report "all branches current" without per-PR `behind_by`.
- Do not stop at "update-branch failed (conflicts)" without attempting local resolution on the PR branch when a worktree or checkout exists.
- Do not post "Okay, please review it." or any other nudge on a PR where the Comment Triage Gate (§6.5) has not passed this run.
- Do not use timestamp comparison ("comments newer than my last reply") instead of full conversation reconstruction.
- Do not post a bulk nudge on every PR in a multi-PR pass without running the triage gate per PR.

## Complete OSS check scope

When `/oss` complete mode reaches the check phase:

- check only the PR created in the same run unless the user asked otherwise
- wait for CI and bot checks to finish before treating the PR as ready
- fix, reply, sync, and re-check until the PR is ready for maintainer review or a blocker is reported
- post a humanized maintainer nudge when checks pass and feedback is resolved
- run cleanup only if the PR is already merged, closed, rejected, or superseded

## CI and bot wait strategy

Use this when checks or bots are still running.

1. Run `gh pr checks <pr>` and inspect pending, in-progress, or queued jobs.
2. Re-check every 2-5 minutes while checks are pending.
3. Stop waiting after 30 minutes or 8 re-checks, whichever comes first, and report `pending` with the last known state.
4. If CodeRabbit, daosubot, or similar bots have not commented yet, wait through at least 2 re-check cycles before treating bot feedback as absent.
5. Do not post a maintainer nudge while required checks are pending or failing.
6. After checks finish, handle failures before nudging maintainers.

## Required CI labels

Some repositories require maintainer-only labels before workflows run.

1. Inspect PR checks and comments for messages about missing labels such as `ci`, `run-ci`, or `ok-to-test`.
2. If workflows are blocked by a missing label and only maintainers can add it, post a short humanized request:

```text
Could a maintainer add the required CI label so the workflows can run on this PR?
```

3. Record `next_action: wait for CI label` in `~/.oss-memory`.
4. Do not treat the PR as ready for review until required checks have had a chance to run.

## Inspection commands

Prefer these calls, adjusted for the repository and PR number:

```bash
gh pr view <pr> --json number,title,state,isDraft,author,authorAssociation,baseRefName,headRefName,headRepositoryOwner,headRepository,mergeStateStatus,reviewDecision,statusCheckRollup,latestReviews,comments,commits,url
gh pr checks <pr>
gh api repos/<owner>/<repo>/pulls/<pr>/comments
gh api repos/<owner>/<repo>/issues/<pr>/comments
gh api repos/<owner>/<repo>/pulls/<pr>/reviews
```

**Unresolved review threads (mandatory in deep check; recommended always):** query GraphQL review threads for every open PR. Do not rely on the PR conversation tab alone.

**Reliable GraphQL invocation** — `-f query=@file.graphql` often fails in agent shells. Prefer stdin JSON:

```bash
python3 -c "
import json, subprocess
q = open('/tmp/gql-threads.graphql').read()
payload = json.dumps({'query': q, 'variables': {'owner': '<owner>', 'name': '<repo>', 'number': <pr>}})
subprocess.run(['gh','api','graphql','--input','-'], input=payload, text=True, check=True)
"
```

Query file (`/tmp/gql-threads.graphql`):

```graphql
query($owner: String!, $name: String!, $number: Int!) {
  repository(owner: $owner, name: $name) {
    pullRequest(number: $number) {
      reviewThreads(first: 50) {
        nodes {
          id
          isResolved
          path
          line
          comments(first: 20) {
            nodes { author { login } body createdAt }
          }
        }
      }
    }
  }
}
```

Inline one-liner (when variables work):

```bash
gh api graphql -f query='
  query($owner:String!, $name:String!, $n:Int!) {
    repository(owner:$owner, name:$name) {
      pullRequest(number:$n) {
        reviewThreads(first:50) {
          nodes { id isResolved path line comments(first:20) { nodes { author { login } body createdAt } } }
        }
      }
    }
  }' -f owner=<owner> -f name=<repo> -F n=<pr>
```

If GraphQL fails, fall back to grouping `gh api repos/<owner>/<repo>/pulls/<pr>/comments --paginate` by thread root (`in_reply_to_id` or comment `id`) and run §2d on each group. Report the GraphQL error; do not skip line threads.

**PR comments vs linked issue comments:** `issues/<pr>/comments` is the PR timeline only. It does **not** include comments on the linked issue (e.g. issue `#16422` when the PR is `#16423`). When `issue_url` exists in `~/.oss-memory`, always fetch linked-issue comments separately:

```bash
gh issue view <linked_issue_number> --repo <owner>/<repo> --json comments --jq '.comments[] | {author: .author.login, createdAt, id, body}'
```

If GitHub authentication or permissions fail, stop that action, mark the entry `blocked`, and report exactly what could not be checked.

## Classification

Classify every signal before acting:

- **Maintainer feedback**: humans with write, triage, maintain, or owner roles; repo maintainers; project members clearly acting as reviewers.
- **Reviewer feedback**: humans who left requested changes, review comments, or concrete suggestions even if their role is unclear.
- **Bot feedback**: CodeRabbit, daosubot, reviewdog, Copilot, pre-commit, CI bots, linters, or automation accounts.
- **Community comments**: everyone else. On the **linked issue**, treat substantive analysis, scope suggestions, or follow-up ideas as reply-worthy even when no code change is requested in the same PR — especially when the comment arrived after your last issue reply and references your PR by number.

Actionable feedback must name a concrete problem or requested change. Examples: failing test, wrong type, missing docs, stale snapshot, broken edge case, unclear API behavior, naming that violates project conventions, a specific line-level suggestion, or a request for screenshot/visual evidence on frontend or UI PRs. On linked issues, also treat as actionable: detailed technical analysis that shapes scope, asks whether a follow-up belongs in the same PR, or flags a failure mode your fix does not yet cover — reply even when the immediate patch stays minimal. Non-actionable feedback includes praise with no question, generic suggestions with no change requested, duplicate bot chatter, or broad product direction that needs user judgment.

## Full check flow

Run this sequence for each selected PR.

### 1. Resolve terminal PR states

1. If the PR is merged, record `next_action: cleanup`, note final status `merged`, and do not comment.
2. If the PR is closed without merge:
   - Read maintainer and reviewer comments since `last_checked_at` (or since `archived_at` for archive entries being rescanned).
   - If a maintainer gives a **recovery path** (accidental close, wrong branch, cherry-pick/force-push/reopen steps, rebuilt commit SHAs), treat as `needs-action` — not terminal. Do not archive. Execute or report the recovery steps.
   - If the close is intentional (rejected, duplicate, superseded, needs design), record `next_action: cleanup`, note `closed` or `rejected`, and archive only after the maintainer thread is read.
   - Do not comment on intentional closes unless the user asked.
3. If the PR is draft, inspect feedback and CI, but do not post review nudges. Set `next_action` to make the PR ready or wait if nothing is pending.

### 2. Collect feedback

1. Read latest reviews, **PR** comments, review comments, and unresolved review threads.
2. If the tracked entry has `issue_url`, read **linked-issue** comments separately (see Inspection commands). Do not assume PR comment APIs cover the linked issue.
3. Group comments by source: maintainers, reviewers, bots, community.
4. Deduplicate repeated bot findings. Keep the most recent concrete instance and link it to the file or line when possible.
5. Separate already-addressed comments from unresolved ones. A comment is addressed when a later commit fixes it, a thread is resolved, or a later reply explains why no change is needed.

### 2a. Detect unreplied linked-issue comments

For each tracked PR with `issue_url`:

1. List linked-issue comments in chronological order.
2. Find the contributor's last comment on that issue (usually `Opened PR #…` or a prior reply).
3. Flag any later comment from someone else that:
   - references the PR or fix by number/name, or
   - adds scope, severity, follow-up, or test ideas, or
   - is longer than a short +1 with no substance.
4. If flagged and no contributor reply exists after it, mark the entry `needs-action` and reply on the **linked issue** (not only the PR). Record `last_issue_reply_at` and the comment URL in `~/.oss-memory`.
5. During `/oss check all`, do not skip this step for speed. Branch-freshness batching does not replace per-PR linked-issue comment reads.

### 2b. Maintainer/reviewer tail audit (mandatory)

Run on **every** `/oss check`, including single-PR checks. Branch sync alone does not clear human feedback.

1. Fetch the full PR conversation (paginate if needed):
   - `gh api repos/<owner>/<repo>/issues/<pr>/comments --paginate` (PR timeline only)
   - `gh api repos/<owner>/<repo>/pulls/<pr>/comments --paginate` (line / review threads)
   - GraphQL `reviewThreads` (see Inspection commands)
2. Exclude bots (CLAassistant, dependabot, coderabbitai, github-actions, dosubot, etc.) and the contributor's own login.
3. **Per-thread audit for line comments:** group `pulls/<pr>/comments` by thread root. For each thread with a human maintainer/reviewer message, the thread is unresolved unless the contributor posted a reply **in that thread** (`in_reply_to` chain) after the maintainer's last message, or the thread is marked resolved on GitHub.
4. **PR timeline audit:** sort remaining human timeline comments by time. Find the contributor's latest timeline comment. Mark unresolved when any maintainer/reviewer timeline comment after that time asks a question or requests action.
5. Do **not** use PR-wide "contributor commented later" to clear a line thread. Example failure: [dify#38192 fatelei `logger.error / logger.warning`](https://github.com/langgenius/dify/pull/38192#discussion_r3502847137) — a later bulk sync comment on the PR timeline that mentions fatelei does not answer the line thread; reply with `in_reply_to` on `pulls/38192/comments`, then resolve the thread.
6. If unresolved → `needs-action`. Fix, push, in-thread reply (§2d), then `waiting-review` only when §2d passes.
7. In the per-PR report, list each human comment: author, date, thread type (timeline / line), resolved yes/no, action taken.

**Failure mode to avoid:** SigNoz #11877 — branch synced and memory said "no unresolved threads" while @H4ad's screenshot-authenticity comment had no fix. Syncing `main` is not a reply.

**Partial replies do not resolve the ask:** if a maintainer asked for video and the contributor only offered a photo, the ask stays open until video, a real-app screenshot, or a short explanation plus acceptable substitute is posted.

### 2c. Frontend / UI visual evidence gate

When a maintainer requests video, screenshot, screen recording, or questions whether visuals show the real app:

1. Capture from the **running product** (local `pnpm dev`, docker, or repo-documented setup). Not a standalone mock HTML file, not a synthetic component page passed off as the app.
2. Include real UI chrome (nav, sidebar, branding) relevant to the change.
3. Replace bad assets in the PR description and/or post a PR comment with the new URL. If a prior screenshot was wrong, acknowledge it briefly.
4. If local run is blocked, record the blocker and do **not** mark the visual ask resolved with a fake demo.

Fork release assets and user-attachments are valid only when the image came from a real app capture.

### 2d. Review thread reply protocol (mandatory for line comments)

When a maintainer or reviewer leaves a **line comment** or review-thread message (`pulls/<pr>/comments`, or GraphQL `reviewThreads` with `isResolved: false`):

1. **Read** the thread and the cited file/line.
2. **Fix** in code/tests if the ask is in scope; commit and **push** before replying.
3. **Reply in the thread** — not only on the PR timeline. The REST endpoint `POST /repos/{owner}/{repo}/pulls/{pr}/comments` silently ignores `in_reply_to`; only the GraphQL `addPullRequestReviewThreadReply` mutation actually appends to an existing review thread. Use the GraphQL mutation:

```bash
python3 -c "
import json, subprocess
payload = {
  'query': 'mutation(\$threadId: ID!, \$body: String!) { addPullRequestReviewThreadReply(input: {pullRequestReviewThreadId: \$threadId, body: \$body}) { comment { id } } }',
  'variables': {'threadId': '<thread-id>', 'body': '<reply body>'}
}
subprocess.run(['gh','api','graphql','--input','-'], input=json.dumps(payload), capture_output=True, text=True, check=True, timeout=30)
"
```

The `<thread-id>` is the GraphQL `PRRT_...` value from `reviewThreads` (not a comment id). Pass the body through the Maintainer Voice Gate before posting. **Do not** call `gh api ... -F body=@file` or `-F in_reply_to=...` — `in_reply_to` is not part of that endpoint, and `-F body=...` hangs ~2 min on agent shells. The Python `--input -` form completes in ~3s.

4. **Resolve the thread** after the fix is pushed and the in-thread reply is posted (when the ask is addressed):

```bash
gh api graphql --input - <<'EOF'
{"query":"mutation($id:ID!){ resolveReviewThread(input:{threadId:$id}){ thread { isResolved } } }","variables":{"id":"<threadId from GraphQL>"}}
EOF
```

5. Record the discussion URL (e.g. `#discussion_r<id>`) in `~/.oss-memory` notes.

**Order:** fix → push → in-thread reply → resolve thread. Never resolve before push.

**Bulk status comments** (`Synced with main…`, `CI re-running…`) on the PR timeline are for optional follow-up only. They do **not** satisfy §2d and must not be used instead of in-thread replies when line feedback exists.

### 3. Act on maintainer and reviewer comments

1. Maintainer requested changes come first. If the requested change is clear and in scope, make the smallest code/doc/test change that satisfies it.
2. Read nearby code and tests before editing. Match repository style and avoid unrelated cleanup.
3. Run focused verification for the touched area.
4. Commit per **Commit granularity** in `SKILL.md`: one commit per distinct feedback theme or thread when feasible; do not bundle unrelated fixes into a single "address review" commit.
5. Push once after all fix commits are ready.
6. Reply after the fix is pushed or otherwise visible:
   - **Line thread:** §2d — `in_reply_to` on `pulls/<pr>/comments`, then resolve thread.
   - **PR timeline / linked issue:** comment on that surface with what changed and verification run.
   - `Fixed in <short-sha>. I updated <area> and ran <verification>.`
   - `I checked this against <file/symbol>. I think the current behavior is intentional because <reason>; happy to adjust if you prefer <alternative>.`
7. If feedback is vague, conflicts with project direction, or requires product judgment, do not guess. Mark `blocked`, summarize the question, and ask the user.
8. When a maintainer requests frontend screenshots, video, or demo: follow §2c. Run the app locally when possible. Commit assets under `.github/pr-assets/pr-<number>/` when the repo accepts that; otherwise use fork release assets or GitHub user-attachments from a real capture. Never substitute mock HTML or synthetic demos for the app.
9. If `gh pr comment` hangs on a long markdown body, post via `gh api repos/<owner>/<repo>/issues/<pr>/comments -f body=...` instead.
10. If `gh issue create` or `gh pr create` hangs with no output, use the REST API instead:
    - `gh api repos/<owner>/<repo>/issues --input /tmp/issue.json`
    - `gh api repos/<owner>/<repo>/pulls --input /tmp/pr.json`
    Delete the temp JSON after success.

### 4. Act on CodeRabbit, daosubot, and other bot feedback

1. Review CodeRabbit, daosubot, reviewdog, Copilot, pre-commit, linter, and CI-bot comments.
2. Treat bot comments as action items only when they identify a concrete code, test, lint, type, docs, or CI issue.
3. Verify each concrete bot finding against the code. Do not apply suggestions blindly.
4. Fix true positives that are in scope. Keep the patch narrow and run focused verification.
5. Prefer one commit per distinct bot finding or concern when multiple fixes land on the same PR (see **Commit granularity** in `SKILL.md`).
6. Leave false positives unchanged and reply only if the bot comment is blocking review or likely to confuse maintainers. Use a short technical reply:
   - `I checked this one. The existing path is intentional because <reason>, so I left it unchanged.`
7. If a bot finding overlaps with maintainer feedback, handle it as maintainer feedback and mention both in the reply.

### 5. Handle CI

1. Run `gh pr checks <pr>` and inspect failing or pending jobs.
2. For failing checks, open the failing job details or logs before changing code.
3. If the failure is caused by the PR and is in scope, fix it, run the closest local command, and push the branch when safe.
4. If the failure is external, flaky, infrastructure-related, or inaccessible, mark `blocked` or `waiting-review` with a note. Do not fabricate a local pass.
5. If checks are pending, report them as pending, wait, and re-check. In `/oss` complete mode, do not post a maintainer nudge until required checks finish or the repo treats them as non-blocking.
6. If bots such as CodeRabbit or daosubot have not finished commenting yet, wait and re-check before deciding the PR is ready.

### 6. Handle branch freshness

1. Always check branch freshness during every `/oss check`, even if the PR page looks clean. Use `mergeStateStatus`, base branch, head branch, and compare data when available.
2. For GitHub, prefer `gh api repos/<owner>/<repo>/compare/<base>...<headOwner>:<headBranch>` and record `behind_by`, `ahead_by`, and `status`. Treat any `behind_by > 0`, `diverged`, stale-base banner, or missing recent base commit as out of date.
3. Before updating a branch, read and follow `/Users/harshkashyap/.claude/skills/git-pushing/SKILL.md`.
4. Treat any out-of-date branch as a mandatory action item, not a passive status note. If the PR branch is behind the base, missing recent base commits, marked stale, or blocked from checks because it is not current, update it when the local checkout and branch ownership are safe.
5. Prefer `gh pr update-branch <pr-url>` for maintainer-allowed remote updates. If that is blocked or unavailable, fetch the latest base branch, switch to the tracked PR branch, verify the working tree does not contain unrelated dirty changes, then update from the latest base using the repository's normal merge or rebase style.
6. If conflicts appear, resolve straightforward conflicts by preserving the PR intent while accepting compatible upstream changes. Read the conflicted files and nearby tests before choosing resolutions.
7. Stop and ask the user only when conflict resolution requires product judgment, deletes substantial user work, changes public behavior beyond the PR scope, or the local/remote branch relationship is unsafe.
8. Never use destructive reset, branch deletion, or force-push without explicit user approval.
9. If local state is dirty with unrelated work, the checkout is missing, or local and remote branch history is unsafe, stop and report the blocker instead of rewriting history. If `gh pr update-branch` fails with a missing `workflow` OAuth scope, fall back to local `git fetch upstream <base>`, merge or rebase on the PR branch, and push to origin — do not treat workflow scope alone as a hard stop.
10. After updating or resolving conflicts, re-run the compare check. Do not nudge maintainers, request review, or mark the PR `waiting-review` until the branch is confirmed current (`behind_by: 0`) or the blocker is recorded.
11. After a successful update, inspect `gh pr checks <pr>` when available, run focused verification if code changed locally, and push normally if PR maintenance permission is clear.
12. Record the sync or blocker in `last_action` and set `next_action` based on the new CI and review state.

### 6.5. Comment Triage Gate (MANDATORY before any nudge or "ready" report)

**Purpose.** This gate exists to prevent the failure where an agent posts "Okay, please review it." or any other nudge on a PR that still has buried or unresolved feedback. Posting a nudge on a PR with an unanswered reviewer comment is a hard error, not a stylistic issue.

**When this gate fires.** Run this gate for **every** PR in scope, after §2a–§2d and §3–§6, and **before** deciding whether to nudge, mark the PR `waiting-review`, or report a final summary. No exceptions.

**Step A — Reconstruct every conversation (no shortcuts).** For each PR, walk each surface independently and build a chronological list of who spoke last:

- Timeline (`issues/<pr>/comments`)
- Review threads (GraphQL `reviewThreads`, paginated to `hasNextPage == false`)
- Review comments (`pulls/<pr>/comments`, including outdated)
- Linked issue comments (if `issue_url` exists)
- Review events (`APPROVED`, `COMMENTED`, `CHANGES_REQUESTED`, `DISMISSED`)

**Never** use timestamp comparisons like "find comments newer than my last reply." Reviewers frequently reply in the middle of an old thread or in the linked issue. The reconstruction must show the *last speaker per conversation*, not the latest timestamp overall.

**Step B — Classify each conversation into exactly one state.** Allowed states (no thread may remain unclassified):

| State | Definition |
|-------|------------|
| `WAITING_FOR_AUTHOR` | Reviewer/maintainer spoke last and asked for a fix, answer, or change |
| `WAITING_FOR_REVIEWER` | You spoke last in the thread (after pushing a fix or replying) |
| `RESOLVED` | Reviewer explicitly confirmed OR thread marked resolved on GitHub |
| `BLOCKED` | External dependency, maintainer decision, or another PR required |
| `NEEDS_SCREENSHOT` / `NEEDS_VIDEO` / `NEEDS_CI` / `NEEDS_REBASE` / `NEEDS_BENCHMARK` | Specific concrete asks |
| `INFORMATIONAL` | Comment requires no action |

**Step C — Apply red-flag prohibitions (hard).** The following conditions **MUST** block any nudge, "please review it" comment, or `waiting-review` status. If any red flag is true, the PR is **NOT ready** and the next action is to fix or reply — not to nudge.

| Red flag | Why it blocks a nudge |
|----------|------------------------|
| Any conversation in `WAITING_FOR_AUTHOR` | The reviewer asked for something; nudging ignores them |
| Any unresolved GraphQL review thread (`isResolved: false`) | Thread is open on GitHub; nudging does not close it |
| Any maintainer/reviewer comment in the last 14 days that has no in-thread contributor reply after it | A reviewer is waiting on you, not the other way around |
| A bulk "synced with main" or "ready" timeline comment that was posted without an `in_reply_to` reply on the actual line thread | Timeline comments do not satisfy §2d; the line thread is still open |
| Linked-issue has a maintainer comment after your last issue reply | You owe the issue a reply, not a nudge |
| Visual evidence (screenshot/video) was requested and not yet provided with the running app | The ask is open |
| Bot feedback (CodeRabbit/daosubot/reviewdog/Copilot) flagged a concrete, in-scope issue and you have not pushed a fix or replied with a false-positive reason | Bot feedback counts |
| `behind_by > 0` or branch not verified current | Branch sync is not a fix |
| Required CI checks pending or failing | CI is not yet green |
| Same-day duplicate of a recent nudge and the user did not explicitly ask to nudge | Repetition is pressure |

**Step D — Pass / fail.** The gate PASSES only if every conversation is `WAITING_FOR_REVIEWER`, `RESOLVED`, or explicitly `BLOCKED` (with the blocker recorded), AND none of the red flags above apply. If the gate fails:

1. Do NOT post a nudge.
2. Do NOT mark the PR `waiting-review`.
3. Do NOT report the PR as "ready" or "no action needed."
4. Proceed to **Section 6.6 — Per-PR Fix Loop** for every red flag.
5. After the loop resolves every flag, re-run the gate. Repeat until it passes.

**Forbidden shortcuts (also enumerated at the top of `pr_check.md`):**

- ❌ "Comments look quiet" → nudge.
- ❌ No comment found in the last 24 hours → nudge.
- ❌ `mergeStateStatus: CLEAN` → nudge.
- ❌ `~/.oss-memory` says `waiting-review` → trust it without re-running §2b.
- ❌ Posting a bulk sync comment ("Synced with latest main. Okay, please review it.") on a PR with an open line thread.
- ❌ "Branch is current and CI is green" → nudge, ignoring an unresolved review thread.
- ❌ Posting the same nudge text on every PR in a multi-PR pass.

### 6.6. Per-PR Fix Loop (the complete flow, end to end)

**Purpose.** When the Comment Triage Gate fails on a PR, the agent must execute this exact 8-step loop **before** considering the PR ready, before nudging, and before moving to the next PR.

This loop is the **only** acceptable response to an unresolved reviewer comment. Do not skip a step. Do not reorder steps (the order is part of the contract).

#### Step 1 — Locate the PR and its branch

```bash
# Confirm the PR exists and capture head/base branches
gh pr view <pr> --repo <owner>/<repo> \
  --json number,title,state,isDraft,headRefName,baseRefName,headRepositoryOwner,headRepository,url
```

Record: `pr_number`, `head_branch`, `base_branch`, `head_repo_owner`, `head_repo_name`. The contributor must work on `head_branch`, not on `main` / `base_branch` directly.

#### Step 2 — Confirm the failing conversation(s)

Re-read every conversation that the Comment Triage Gate flagged as `WAITING_FOR_AUTHOR` or unresolved. For each, capture:

- Thread ID (GraphQL `PRRT_...` for review threads, comment ID for timeline)
- File path and line (for review threads)
- Reviewer login
- Exact ask (verbatim from the comment body)
- Linked PR or issue if any

Do not proceed if the failing conversation set is empty — re-run the gate.

#### Step 3 — Check out the PR branch locally

```bash
# Fetch and check out the PR head branch
git fetch origin <head_branch>
git checkout <head_branch>
git status   # confirm clean tree, on correct branch
git rev-parse --abbrev-ref HEAD   # confirm branch name
```

**Hard rules:**

- Work only on the PR's `head_branch`. Never commit fixes to `main`, `master`, or the base branch.
- If the local checkout does not exist, the worktree is dirty, or the branch is missing locally, stop and report. Do not create a new branch to "fix" an existing PR.
- If the remote branch is ahead of local, fast-forward only (`git pull --ff-only`) or stop and ask. Never rebase, reset, or force-push without explicit approval.

#### Step 4 — Fix the issue

For each failing conversation:

1. Open the cited file and line.
2. Implement the minimal change that addresses the ask.
3. Add or update tests when the ask is "add tests," "regression," or "missing coverage."
4. Run focused verification (`pytest path/to/test`, `pnpm test`, etc.) before committing.
5. If multiple failing items exist on one PR, commit **per logical unit** (see `SKILL.md` Commit Granularity) so the maintainer can scan the timeline.

Do not fix unrelated issues in the same commit. Do not introduce new abstractions. Do not reformat untouched lines.

#### Step 5 — Commit and push

```bash
git add <paths>           # stage only files for this fix
git commit -m "fix(scope): <short description matching repo conventions>"
git push origin <head_branch>
```

Use `/clean-slop` on the commit message before committing. Use `/git-pushing` for any non-trivial push (force-with-lease, recovery, etc.).

#### Step 6 — Reply in the correct thread (NOT on the timeline)

**For line / review-thread comments** (the most common case):

- Reply using GraphQL `addPullRequestReviewThreadReply` with `pullRequestReviewThreadId` set to the `PRRT_...` ID from §1. See §2d for the working GraphQL snippet.
- Pass the reply through the Maintainer Voice Gate (clean-slop → voice profile Formal → humanizer `--code`) before posting.

**For timeline comments:**

```bash
gh api repos/<owner>/<repo>/issues/<pr>/comments \
  -F body="<reply through Maintainer Voice Gate>"
```

**For linked-issue comments:**

```bash
gh issue comment <issue> --repo <owner>/<repo> --body "<reply through Maintainer Voice Gate>"
```

**Order is strict:** push → reply. Never reply before the fix is visible on the branch.

#### Step 7 — Resolve the thread (only after the in-thread reply)

```bash
gh api graphql --input - <<'EOF'
{"query":"mutation($id:ID!){ resolveReviewThread(input:{threadId:$id}){ thread { isResolved } } }","variables":{"id":"<threadId from GraphQL>"}}
EOF
```

Skip this step for timeline and linked-issue conversations — those have no resolve button.

#### Step 8 — Move on (only after every flag is cleared)

After Step 6 (and Step 7 for review threads):

1. Re-run the Comment Triage Gate (Section 6.5).
2. If the gate still fails, loop back to Step 2 for the next failing conversation.
3. If the gate passes AND no other action is pending, the PR is ready. Proceed to **Section 7** for the nudge decision.
4. If the gate passes AND the user asked to nudge now AND all cooldown rules pass, post the nudge per Section 7.
5. Update `~/.oss-memory` (`last_action`, `next_action`, ledger entry).
6. Move to the next PR in the inventory. Do not batch-comment on multiple PRs in one run unless the user explicitly asked.

**Forbidden shortcuts in the loop:**

- ❌ Edit code on `main` instead of the PR branch.
- ❌ Reply on the PR timeline when the ask was on a line thread.
- ❌ Resolve a thread before the push.
- ❌ Post a bulk "Okay, please review it." on multiple PRs without running the triage gate per PR.
- ❌ Mark the PR `waiting-review` while a red flag from §6.5 is still open.
- ❌ Move to the next PR while this PR still has `WAITING_FOR_AUTHOR` conversations.

### 7. Decide whether to nudge

**Readiness gates** — ALL must be true before any nudge:

- PR is open.
- PR is not draft.
- CI is passing or the repository has no required checks.
- Branch is mergeable, verified current with the latest base (`behind_by: 0` when compare data is available), and not known to be stale or diverged.
- **The Comment Triage Gate (§6.5) has been run for this PR in this run and PASSED.** Every conversation is `WAITING_FOR_REVIEWER`, `RESOLVED`, or explicitly `BLOCKED` with the blocker recorded. None of the red flags in §6.5 Step C apply.
- There is no unresolved maintainer or reviewer feedback.
- There is no unresolved concrete bot feedback from CodeRabbit, daosubot, reviewdog, Copilot, CI bots, or linters.
- The PR has not already received a similar recent comment from the user.
- The cooldown rules below are satisfied.

**Nudge policy by context:**

| Context | Extra timing rules | Default message |
|---|---|---|
| `/oss` complete Step 8 (fresh PR) | Optional step; skip if `last_nudge_at` is same calendar day | `Hey, this PR is ready for review when you have a chance. Happy to adjust if anything needs changing.` |
| `/oss check` | 7 days since last maintainer activity; `last_nudge_at` empty or ≥14 days old; skip if nudged same calendar day unless user asked | `Okay, please review it.` |
| User asks to nudge now | Readiness gates only; user overrides cooldown | User's wording, or check default |

**Message rules:**
- Complete mode uses the longer default only in Step 8. Check mode uses the short default only in `/oss check`.
- Do not mix messages across modes unless the user explicitly asks.
- Use the user's exact wording when they request a specific nudge text.

Run the maintainer prose pipeline before posting any nudge or review reply to maintainer feedback.

Short sync nudges after an explicit bulk-comment request (for example, "add comments if not added today") may use fixed templates such as `Synced with latest main. Okay, please review it.` without re-running humanizer on each PR, as long as the text is plain and repo-specific variants (CLA, ci label, fork deploy auth) are accurate.

Keep nudges short. Do not pressure maintainers, repeatedly tag people, or mention automation. After posting, update `last_nudge_at`, `last_action`, and `next_action` in `~/.oss-memory`.

### 8. Branch cleanup (deep check and when user asks)

After checking open PRs, clean merged/closed work:

1. From `gh pr list --state merged` and `--state closed`, collect `headRefName` values that are no longer open.
2. Delete matching branches on the fork remote: `gh api -X DELETE repos/<fork>/git/refs/heads/<branch>` (skip branches still tied to open PRs).
3. In the local clone/worktree for that repo: `git fetch origin --prune`, then `git branch -D <branch>` for the same merged/closed branches.
4. Do not delete branches for open PRs or branches with unsafe/local-only work. Report skips.
5. Record deleted branch names in `last_action` and `~/.oss-memory` notes.

Do not close open PRs as stale unless the user explicitly asks or a maintainer marked them duplicate/superseded.

## Action rules

When fixes are needed:

- Read the affected code and nearby patterns before editing.
- Keep changes scoped to the feedback.
- Do not bundle unrelated cleanup.
- When fixing multiple items on the same PR, prefer one commit per distinct theme (see **Commit granularity** in `SKILL.md`); push once after all fix commits.
- Run focused tests, lint, type checks, or build commands appropriate to the touched files.
- Use `/Users/harshkashyap/.claude/skills/git-pushing/SKILL.md` before any commit, push, rebase, merge, conflict resolution, or recovery command.
- In `complete` or `check` mode, commits and pushes are allowed when they are part of PR maintenance for the tracked branch.
- Do not use `smart_commit.sh` when multiple logical fix commits are intended.
- Commit only if the user explicitly asked for commits, the active workflow clearly includes committing, or PR maintenance requires it.
- Push only if the user explicitly asked for pushing, PR maintenance requires it, or the active workflow clearly includes pushing.
- Reply to maintainer or reviewer comments after the fix is visible on the PR.
- Update tracking memory even when no code changes were needed.

If feedback is vague or conflicts with project direction, summarize it and ask the user before changing code.

## Ledger Updates

After each checked PR, update the active entry:

- `status`
- `last_checked_at`
- `last_action`
- `next_action`
- `last_nudge_at`, only after a successful nudge
- current short commit list, if available

Use `needs-action` when:

- maintainer changes are requested
- concrete bot feedback remains
- CI is failing
- branch conflicts exist
- branch is behind and cannot be updated safely
- unreplied substantive linked-issue comments remain
- unanswered maintainer/reviewer PR comments remain (§2b tail audit)
- unresolved line review threads or missing in-thread replies (§2d)
- unmet visual evidence request (§2c)
- PR recovery steps are pending

Use `waiting-review` when:

- PR is open
- no action is needed
- CI is passing or pending without failures
- §2b tail audit shows no unresolved human PR comments
- §2d satisfied — no unresolved line threads; each addressed thread has in-thread reply + resolve when applicable
- no unresolved review threads or concrete bot findings remain

Use `blocked` when:

- GitHub authentication fails
- repository path is missing
- branch cannot be found
- CI details are inaccessible
- maintainer feedback requires product judgment

## Final Report

### Shallow check (single PR, no deep-check trigger)

```text
OSS check complete.

Project: <name>
Status: PR / Maintainer / Bot / CI / Branch
Actions: ...
Verification: ...
Next: ...
```

### Deep check / `/oss check all` / `/oss check <project>` (mandatory format)

Group by repository. Put actionable items first. Include counts.

```text
## OSS check complete — <owner>/<repo>

| Metric | Result |
|--------|--------|
| PRs checked | N open (+ M merged/archived this run) |
| Human comments addressed | count + PR numbers |
| Bot comments resolved | count + PR numbers |
| Branches updated | count + PR numbers (note conflicts resolved locally) |
| Branches/PRs cleaned up | remote/local branch names deleted |
| Follow-up comments posted | count or "skipped — already posted <date>" |
| CI | per-PR notes; pending jobs with poll count if stopped early |

### Per-PR table (every open PR)

| PR | Title | behind_by | Threads | Human | Bot | CI | Action taken |
|----|-------|-----------|---------|-------|-----|-----|--------------|
| #... | ... | 0 | 0 / resolved | @user: line ask → in-thread reply + resolved | pass | synced / §2d reply |

**Human column:** list each maintainer/reviewer comment with thread type (`timeline` or `line`). For line threads, note `in_reply_to` reply URL or `unresolved`. Do not write `none` without running §2b and §2d.

### Remaining blockers

| Blocker | PRs | Notes |
|---------|-----|-------|
| ... | ... | ... |
```

A deep check is **not complete** without the per-PR table and blockers section, even when no code changed.
