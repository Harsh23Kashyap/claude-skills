# `/oss --check all` — OSS Deep Check (All Repositories)

## Purpose

Move every open PR toward completion by auditing every review comment (including buried, follow-up, and outdated), fixing valid feedback, syncing branches, ensuring CI passes, replying in the correct review thread, and cleaning up merged branches.

**Treat this prompt as an operating procedure with phases, not a checklist.**
Each phase has mandatory outputs and stop conditions. You cannot skip a phase.

**Non-negotiable rule:** A PR cannot be marked as checked until the JSON Conversation Ledger shows every conversation in `WAITING_FOR_REVIEWER`, `RESOLVED`, or explicitly `BLOCKED` state — AND Playwright UI validation confirms no unresolved markers.

---

## Required Skills

### 1. `/git-pushing`
Read `~/.claude/skills/git-pushing/SKILL.md` BEFORE any git operation.
Always inspect first: `git status`, `git branch --show-current`, `git remote -v`.

Safety rules:
- Prefer `git push --force-with-lease` over `--force`.
- NEVER `git reset --hard`.
- NEVER delete branches without approval.
- Do NOT use `smart_commit.sh` when multiple logical commits are appropriate.
- If `gh pr update-branch` fails on conflicts, resolve locally and push.

### 2. `/humanizer`
Read `~/.claude/skills/humanizer/SKILL.md` BEFORE posting any GitHub comment.

Process:
1. Draft comment
2. `/clean-slop`
3. Read `~/Documents/Voice_Profile/voice-profile.md` (Formal section)
4. `/humanizer --code`
5. Confirm wording is direct, natural, specific, free of AI-style phrasing.

Never mention Claude, Cursor, Codex, or any AI tooling.

---

## Operating Procedure — Mandatory Phases

You MUST execute these phases IN ORDER for every PR. You MAY NOT skip or reorder.

### Phase 0 — Pre-Flight

Per repository:
1. Read `~/.oss-memory` and archive merged/closed PRs.
2. List open PRs:
   ```bash
   gh pr list --repo <owner>/<repo> --author @me --state open \
     --json number,title,headRefName,url
   ```
3. List merged PRs:
   ```bash
   gh pr list --repo <owner>/<repo> --author @me --state merged --limit 30
   ```
4. List closed PRs:
   ```bash
   gh pr list --repo <owner>/<repo> --author @me --state closed --limit 20
   ```

**Stop condition:** You have a complete inventory of open PRs to check.

---

### Phase 1 — Conversation Discovery (Per PR)

Reconstruct EVERY conversation across FIVE mandatory data sources. NEVER skip a source.

#### Source 1 — Timeline Comments
```bash
gh api repos/<owner>/<repo>/issues/<pr>/comments --paginate
```
Paginate fully. Read every page. Construct chronological timeline conversation.

#### Source 2 — Review Comments
```bash
gh api repos/<owner>/<repo>/pulls/<pr>/comments --paginate
```
Includes inline, file-level, replies, and OUTDATED comments. Read outdated — they may still contain unresolved requests.

#### Source 3 — Review Threads (GraphQL) — MANDATORY

Use GraphQL `reviewThreads`. Paginate until `hasNextPage == false`. One response is NEVER enough.

```graphql
query($owner:String!,$repo:String!,$number:Int!,$cursor:String){
  repository(owner:$owner,name:$repo){
    pullRequest(number:$number){
      reviewThreads(first:100,after:$cursor){
        pageInfo{ hasNextPage endCursor }
        nodes{
          isResolved
          path
          comments(first:100){
            nodes{ author{login} body createdAt }
          }
        }
      }
    }
  }
}
```

If GraphQL fails, fall back to grouping REST review comments by `in_reply_to_id`.

#### Source 4 — Review Events
```bash
gh pr view <pr> --repo <owner>/<repo> --json reviews
```
Inspect every review state: `APPROVED`, `COMMENTED`, `CHANGES_REQUESTED`, `DISMISSED`.
If `CHANGES_REQUESTED`, verify EVERY requested change has been addressed.

#### Source 5 — Linked Issue
If `issue_url` exists:
```bash
gh issue view <issue> --json comments
```
Read chronologically. Construct the linked-issue conversation.

**Stop condition:** All five sources retrieved in full. Every maintainer, reviewer, and bot comment is in your reconstruction.

---

### Phase 2 — Conversation Reconstruction

For each surface (Timeline, Review Threads, Review Comments, Review Events, Linked Issue), build a chronological list:

```
Maintainer → You → Maintainer → Maintainer → You → Reviewer → You → Maintainer
```

For each conversation determine:
- Who spoke last
- Whether action is still required
- Whether the reviewer is waiting
- Whether the author is waiting

**NEVER merge conversations across surfaces.** Each surface is independent.

**NEVER assume older comments are obsolete.** Reviewers frequently:
- Reply inside old review threads
- Reopen old discussions
- Add follow-up comments after partial fixes
- Comment on linked issues instead of the PR timeline
- Comment on individual files after approving other portions

---

### Phase 3 — Thread State Machine

Assign every conversation ONE state from this list. NO thread may remain unclassified.

| State | Definition |
|-------|------------|
| `WAITING_FOR_AUTHOR` | Reviewer/maintainer spoke last and requested action |
| `WAITING_FOR_REVIEWER` | You spoke last and pushed a fix or reply |
| `RESOLVED` | Reviewer explicitly confirmed OR thread marked resolved |
| `BLOCKED` | External dependency, maintainer decision, or another PR required |
| `NEEDS_SCREENSHOT` | Reviewer requested a screenshot |
| `NEEDS_VIDEO` | Reviewer requested a video |
| `NEEDS_CI` | Reviewer requested a CI rerun |
| `NEEDS_REBASE` | Branch is behind base |
| `NEEDS_BENCHMARK` | Reviewer requested benchmarks/perf data |
| `INFORMATIONAL` | Comment requires no action |

#### FORBIDDEN Resolution Patterns

These DO NOT resolve feedback:
- New commit
- Force push
- CI passing
- Branch updated
- Timeline comment
- Another thread
- Different maintainer approval

ONLY these resolve feedback:
- Reviewer explicitly confirms
- Thread marked resolved after author reply

---

### Phase 4 — Save Conversation Ledger (Structured JSON) — MANDATORY

Before taking ANY action, write the full discovery to a structured JSON ledger. Save to `~/.oss-memory/ledgers/pr-<number>.json`.

```json
{
  "pr": 123,
  "title": "...",
  "repo": "owner/repo",
  "base_branch": "main",
  "head_branch": "feat/x",
  "behind_by": 0,
  "ahead_by": 5,
  "merge_state": "BEHIND",
  "ci_status": "passing",
  "fetched_at": "2026-07-17T10:51:00Z",
  "conversations": [
    {
      "surface": "timeline",
      "id": "T1",
      "last_speaker": "maintainer",
      "last_speaker_login": "octocat",
      "state": "WAITING_FOR_AUTHOR",
      "requires_reply": true,
      "requires_code_change": false,
      "summary": "Requested rebasing onto latest main"
    },
    {
      "surface": "review_thread",
      "id": "R1",
      "path": "src/api.ts",
      "line": 42,
      "last_speaker": "reviewer",
      "last_speaker_login": "reviewer1",
      "state": "WAITING_FOR_AUTHOR",
      "requires_reply": true,
      "requires_code_change": true,
      "summary": "Rename handleRequest to processRequest"
    },
    {
      "surface": "linked_issue",
      "id": "I1",
      "last_speaker": "you",
      "state": "WAITING_FOR_REVIEWER",
      "requires_reply": false,
      "requires_code_change": false,
      "summary": "Posted update about fix landing"
    }
  ]
}
```

**Stop condition:** The JSON ledger exists on disk with EVERY conversation classified.

EVERY subsequent action MUST reference this ledger:
- Fixes target ledger entries
- Replies linked to ledger entries
- CI checks validate ledger entries
- Final report summarizes ledger state

---

### Phase 5 — Action Execution

For each entry in the ledger, execute the appropriate action:

| State | Action |
|-------|--------|
| `WAITING_FOR_AUTHOR` | Implement fix, push, reply in-thread (NEVER on timeline) |
| `NEEDS_REBASE` | Sync with base, resolve conflicts, push |
| `NEEDS_CI` | Poll CI every 2–5 min, max 30 min, max 8 cycles |
| `NEEDS_SCREENSHOT` | Capture from running app, never fake |
| `NEEDS_VIDEO` | Capture from running app, never fake |
| `BLOCKED` | Record blocker, do not skip |
| `WAITING_FOR_REVIEWER` | No action, but verify review not yet responded |

Use `/git-pushing` for every git op. Use `/humanizer` for every GitHub comment.

After fixing code, ALWAYS:
1. Push the change
2. Reply in the correct review thread (in_reply_to original comment)
3. Resolve the thread ONLY after the reply lands
4. Update the JSON ledger (flip state to `WAITING_FOR_REVIEWER` or `RESOLVED`)

#### Phase 5a — Per-PR Fix Loop (mandatory for every `WAITING_FOR_AUTHOR` ledger entry)

Whenever any ledger entry is in `WAITING_FOR_AUTHOR`, run the **Per-PR Fix Loop** (8 steps) before considering the PR ready. The loop is defined in `references/pr_check.md` §6.6 and applies verbatim here. Summary:

1. Locate the PR and its branch (`gh pr view`).
2. Confirm the failing conversation(s) from the ledger.
3. `git fetch origin <head_branch> && git checkout <head_branch>` (work on the PR's head branch, never on `main`).
4. Fix the issue (minimal change, per-logical-unit commits).
5. Commit and `git push origin <head_branch>`.
6. Reply in the **correct thread** (GraphQL `addPullRequestReviewThreadReply` for line threads; timeline for timeline comments; linked issue for issue-only feedback). Pass through Maintainer Voice Gate first.
7. Resolve the review thread (only for review threads) after the in-thread reply lands.
8. Re-run the JSON Conversation Ledger classification. If any conversation is still `WAITING_FOR_AUTHOR`, loop back to Step 2.

**Never** post a maintainer nudge ("Okay, please review it.", "Hey, this PR is ready…", or any timeline status comment) on a PR while any ledger entry is in `WAITING_FOR_AUTHOR` or while a red flag from the Comment Triage Gate is open. See `references/pr_check.md` §6.5 for the full gate.

**Never** edit code on `main` / `master` / the base branch to "fix" an open PR.

---

### Phase 6 — Playwright UI Validation — MANDATORY

After API analysis and fixes, open the PR in GitHub using Playwright. Verify visually:

- No unresolved conversations visible
- No yellow "unresolved review" markers
- No active "Resolve conversation" buttons
- No reviewer comments awaiting response
- No pending review drafts
- No hidden collapsed conversations
- No outdated threads containing newer replies
- No "Changes requested" banner overlooked

**If the GitHub UI disagrees with the API or ledger, the UI is authoritative.** Investigate until both match.

---

### Phase 7 — Pre-Exit Checklist

Before marking a PR as checked, internally answer:

```
How many human timeline conversations exist?     __
How many review threads exist?                  __
How many review summaries exist?                __
How many linked issue conversations exist?      __
How many are waiting for author?                __
How many are waiting for reviewer?              __
How many are blocked?                           __
How many are resolved?                          __
```

If any conversation is unclassified → restart Phase 1.
If any `WAITING_FOR_AUTHOR` remains → action incomplete.
If Playwright disagrees with ledger → resolve the discrepancy.

A PR is considered checked ONLY if:
- `behind_by` verified
- All review threads audited and ledgered
- Every conversation is `WAITING_FOR_REVIEWER`, `RESOLVED`, or explicitly `BLOCKED` (with blocker recorded)
- Screenshot/video requests addressed or recorded as blocked
- Linked issue checked
- CI passing or pending fix attempted
- Playwright UI validation matches the ledger

---

## Per-Repository Workflow

### Pre-Work
- Archive merged/closed PRs from `~/.oss-memory`
- List open PRs (see Phase 0)

### Per-PR Sub-Checklist
1. Branch freshness check (`behind_by`, `ahead_by`)
2. Phases 1–7 above
3. Sync branch if behind
4. Fix → push → reply → update ledger → Playwright validate

### Priority Order
Always handle work in this order:
1. Maintainer feedback
2. Reviewer feedback
3. Bot feedback
4. CI failures
5. Branch sync

### CI Policy
- Inspect failing jobs
- Fix only PR-related failures
- Poll pending checks every 2–5 min, max 30 min, max 8 cycles

### Branch Cleanup
After every repository:
- Delete remote branches for merged PRs:
  ```bash
  gh api -X DELETE repos/<fork>/git/refs/heads/<branch>
  ```
- Cleanup locally:
  ```bash
  git fetch origin --prune
  git branch -D <branch>
  ```
- NEVER delete branches associated with open PRs.

---

## Follow-Up Nudges

Only post a review reminder if:
- PR is open and not draft
- CI passes
- `behind_by == 0`
- No unresolved review comments
- No unresolved review threads
- No pending bot feedback
- No pending screenshot/video requests

Default reminder: `Okay, please review it.`

Use `/humanizer` before posting.

---

## Forbidden Shortcuts

NEVER:
- Trust `~/.oss-memory` without rechecking
- Assume `mergeStateStatus=CLEAN` means branch is current
- Skip linked issue comments
- Skip GraphQL review threads
- Treat branch sync as answering reviewer feedback
- Reply on the timeline instead of the review thread
- Resolve a thread before pushing the fix
- Skip conflict resolution after `update-branch` fails
- Post GitHub comments without `/humanizer`
- Perform git operations without `/git-pushing`
- Use timestamp-based "new comments since X" logic
- Find comments newer than my latest comment / push / review
- Compare timestamps against my latest reply
- Assume the newest comment is the only unresolved one
- Merge conversations across surfaces
- Skip Playwright UI validation
- Skip the structured JSON ledger
- Mark a PR checked with unclassified conversations
- Ignore outdated review comments
- Skip pagination until `hasNextPage == false`
- **Post "Okay, please review it." or any maintainer nudge while any ledger entry is in `WAITING_FOR_AUTHOR`**
- **Post a bulk nudge across multiple PRs without running the triage gate per PR**
- **Edit code on `main` / `master` / base branch to "fix" an open PR — always work on the PR's head branch**
- **Reply before the push lands on the remote**
- **Resolve a thread before the in-thread reply lands**

---

## Final Report

### Repository Summary Table

| Metric | Result |
|--------|--------|
| PRs Checked | |
| Human Feedback Addressed | |
| Bot Feedback Addressed | |
| Branches Updated | |
| Branches Deleted | |
| Review Reminders Posted | |
| CI Status | |

### Per-PR Audit Table

| PR | Title | behind_by | Threads | Human | Bot | CI | Action |
|----|-------|-----------|---------|-------|-----|-----|--------|

### Remaining Blockers
List every `BLOCKED`, `NEEDS_CI`, `NEEDS_SCREENSHOT`, `NEEDS_VIDEO`, or unresolved dependency.

---

## Quick Invocation

```
/oss --check all — Deep Check
```

For every repository:
1. Phase 0 — list open PRs
2. For each PR: Phases 1–7
3. Save JSON ledger for each PR
4. Validate via Playwright
5. Update ledger
6. Final report

Do not mark a PR as checked until every conversation in the ledger is `WAITING_FOR_REVIEWER`, `RESOLVED`, or explicitly `BLOCKED`.