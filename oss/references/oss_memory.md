# OSS Memory

Use `~/.oss-memory/` as the durable hidden-folder tracker for OSS work. The canonical ledger is `~/.oss-memory/README.md`, outside individual repos, so one ledger can track work across projects.

## Storage Rules

- Create `~/.oss-memory/` if it does not exist.
- Store the active ledger at `~/.oss-memory/README.md`.
- Prefer Markdown with fenced YAML blocks. It is easy to inspect manually and simple to update surgically.
- Never store secrets, tokens, environment variables, full diffs, private messages, or large command output.
- Preserve unrelated project entries when updating one project.
- Treat the ledger as user-owned state. Do not delete active work unless the user asks.

## Suggested Layout

````markdown
# OSS Memory

## Active

### langchain
```yaml
project: langchain
repo: langchain-ai/langchain
local_path: /Users/harshkashyap/Projects/OSS/langchain
branch: contributor/example-branch
upstream_branch: origin/contributor/example-branch
pr_url: https://github.com/langchain-ai/langchain/pull/12345
issue_url: https://github.com/langchain-ai/langchain/issues/67890
issue_title: Add regression coverage for parser edge case
issue_labels:
  - tests
  - help wanted
issue_status: open
issue_source: claimed_existing
issue_selected_reason: Unassigned, no claim comments, small test fix, confirmed by maintainer.
status: waiting-review
last_checked_at: 2026-06-23T17:55:00+05:30
last_nudge_at:
last_action: saved current PR state
next_action: wait for maintainer review
commits:
  - abc1234
notes:
  - Keep scope focused on issue 67890.
```

## Archive

### langchain/pr-12345
```yaml
project: langchain
repo: langchain-ai/langchain
pr_url: https://github.com/langchain-ai/langchain/pull/12345
final_status: merged
archived_at: 2026-06-23T18:10:00+05:30
reason: merged upstream
```
````

If nested fenced blocks make editing awkward, use indented YAML blocks instead. Keep the structure consistent once the file exists.

## Status Values

Use these values for active entries:

- `draft`: PR exists but is not ready for review.
- `open`: PR is open and waiting.
- `needs-action`: maintainer, bot, CI, branch state, linked-issue feedback, or **PR recovery** requires work.
- `waiting-review`: work is ready and no action is needed.
- `blocked`: authentication, permissions, missing repo, or unclear maintainer direction blocks progress.

Use these values when archiving:

- `merged`: PR merged upstream.
- `closed`: PR closed without merge.
- `rejected`: maintainer declined the change.
- `abandoned`: user no longer wants to pursue it.
- `superseded`: replaced by another PR or branch.

## Save Workflow

When `/oss save` runs:

1. Identify the project name from the current repo folder or GitHub remote.
2. Capture repo, local path, branch, upstream branch, associated PR URL, linked issue URL, short commit SHAs, status, and next action.
3. When issue-linked work exists, also capture `issue_title`, `issue_labels`, `issue_status`, `issue_source` (`claimed_existing` or `created_new`), and `issue_selected_reason`.
4. When the linked issue has contributor replies, capture `last_issue_reply_at` (ISO timestamp of the latest reply from the contributor on the linked issue) and optional `pending_issue_feedback` (comment URL + one-line summary when an unreplied substantive comment exists).
5. If an active entry already exists for the same project and branch or PR, update that entry.
6. If multiple active entries exist for the same project, keep them separate by PR or branch.
7. Report exactly what was saved.

## Check Workflow Updates

When `/oss check` runs:

- Update `last_checked_at` every time a tracked entry is checked.
- Update `last_action` only when something changed or an action was taken.
- Update `next_action` after reading PR status, comments, CI, branch state, and linked-issue comment state.
- Set `last_nudge_at` only after successfully posting a maintainer nudge.
- During deep check (`pr_check.md`), update ledger notes for **every** open PR checked, not only entries that needed code changes.
- Set `last_issue_reply_at` after posting a reply on the linked issue; clear `pending_issue_feedback` when that reply addresses the flagged comment.
- Set `pending_issue_feedback` when §2a of `pr_check.md` finds an unreplied substantive linked-issue comment.
- Move completed or rejected entries to `Archive` during `/oss cleanup`, not during ordinary checks unless the user explicitly asks.
- **Never archive on `state: CLOSED` alone.** During check, read the latest maintainer comments first. If they describe accidental close or give recovery steps, keep the entry Active (or restore from Archive) with `status: needs-action` and optional `recovery_pending: true`.
- Optional fields for recovery tracking: `recovery_pending` (bool), `last_maintainer_comment_at` (ISO timestamp), `recovery_pr_url` (when a replacement PR is opened).

## Cleanup Rules

Archive entries when work is complete or no longer relevant but still useful as history. Delete entries only when they are obvious noise or the user asks to forget them.

Before archiving, preserve:

- project
- repo
- PR URL
- issue URL
- final status
- archived timestamp
- reason
- short note on the outcome
