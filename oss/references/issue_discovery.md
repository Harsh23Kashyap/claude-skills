# Issue Discovery

Use this reference during `/oss` and `/oss contribute` before implementing. The goal is to connect work to real open-source project needs instead of creating speculative patches.

For `/oss` complete mode, prefer Path A (fresh unclaimed issue) before Path B (discover and create issue).

## When To Search Issues

Always inspect open issues when:

- the user runs `/oss` or `/oss contribute`
- the task is broad, e.g. "find something to contribute"
- the user asks to work on a repository without naming a specific issue
- the requested change might already be tracked by maintainers

If the user gives a narrow bug fix or explicitly provides an issue URL, still check the linked issue and nearby issue context before coding.

## How To Search

Use `gh` from the target repository when available:

```bash
gh issue list --state open --limit 30
gh issue list --state open --label "help wanted" --limit 20
gh issue list --state open --label "good first issue" --limit 20
gh issue view <number> --comments
gh issue view <number> --json number,title,state,assignees,labels,body,comments,url
```

If labels differ by repository, inspect issue labels from the returned issues and adapt to local naming. Common useful labels include:

- `help wanted`
- `good first issue`
- `bug`
- `docs`
- `tests`
- `contribution welcome`
- `needs reproduction`

Do not rely only on labels. Read the issue body and recent comments before deciding.

## Fresh Issue Priority (Path A)

For `/oss` complete mode, prefer issues that are fresh and unclaimed so effort is not wasted on work someone else already owns.

Treat an issue as claimable only when all are true:

- state is `open`
- no assignee is set
- no recent comment claims the issue
- no linked open PR from another contributor already addresses it
- the issue is actionable and in scope

Read comments for claim language such as:

- "I'll take this"
- "I will work on this"
- "working on this"
- "on it"
- "opened a PR"
- "assigned myself"

Also inspect linked PRs and cross-references before claiming.

**First come, first serve:** if another contributor already claimed the issue in comments, skip it even when unassigned. Do not open a competing PR on the same issue hoping maintainers will merge yours.

Zero comments alone does not make an issue claimable. Always run an open-PR search before claiming or implementing, even when there are no claim comments.

Before claiming, search for open PRs tied to the issue. If another contributor already has an open PR for the issue, skip it. Parallel PRs on the same issue rarely merge.

```bash
gh pr list --repo <owner>/<repo> --search "<issue-number>" --state open
```

If a strong claimable issue exists, comment before coding:

```text
I'd like to work on this. I'll open a PR shortly.
```

Run the maintainer prose pipeline on the claim comment before posting: `/clean-slop` → voice profile **Formal** → `/humanizer --code`.

If GitHub issue search returns nothing useful, ask the user for an issue URL.

## Triage Criteria

Prefer issues that are:

- open and not assigned
- not already claimed in comments
- recently confirmed by maintainers or reproducible from current code
- small enough for a focused PR
- aligned with the user's requested area
- clear about expected behavior
- likely to be accepted without product debate
- fixable with local tests or docs updates

Avoid issues that are:

- already assigned or actively being worked on
- already claimed in comments, even if unassigned
- stale with no maintainer confirmation
- marked duplicate, wontfix, invalid, blocked, or needs design
- broad feature requests with unclear ownership
- contentious architecture changes
- dependent on private services, credentials, or unreleased APIs
- likely to require large refactors

When uncertain, ask the user to choose from a short issue shortlist instead of guessing.

## Shortlist Format

For broad contribution requests, present 2-5 candidates:

```text
Open issues worth considering:
- #123: <title> — unassigned, no claim comments, looks actionable
- #456: <title> — help wanted, small test fix, low risk

Recommended:
- #123 because <reason>
```

Use `AskUserQuestion` when the user must choose an issue.

## Discover And Create Issue (Path B)

Use only when Path A finds no suitable issue.

0. Before filing, search for an existing open issue or your own open PR on the same topic — including work from prior sessions (`~/.oss-memory`, `gh search issues`, `gh pr list --author @me`). If a match exists, resume that issue/PR instead of filing a duplicate.
1. Search existing open issues for duplicates before filing a new one.
2. Inspect the repository for a concrete bug, docs gap, test gap, or small improvement.
3. Use `/reader` at `/Users/harshkashyap/.claude/skills/reader/SKILL.md` when the problem requires reading long files, directories, or repo docs.
4. Verify the problem against current code or tests before filing.
5. If the repository blocks issue creation for outsiders, stop and ask the user whether to continue with a PR only or provide an issue URL.
6. Create a GitHub issue with a humanized title and body.
7. Comment on the issue that you found the problem and are opening a PR.

Issue body should include:

- what is wrong or missing
- where it was found
- how to reproduce, if applicable
- expected behavior
- proposed fix direction, if known

Example issue comment after filing:

```text
I found this while reviewing <area>. I'm opening a PR to address it.
```

Run the maintainer prose pipeline on issue text and comments before posting: `/clean-slop` → voice profile **Formal** → `/humanizer --code`.

Do not create speculative issues or duplicate existing open issues without checking first.

## Linking Work To Issues

When implementing from an issue:

- Restate the issue's expected behavior.
- Mention whether the issue is confirmed, partially confirmed, or unclear.
- Keep the PR scoped to the issue.
- Include the issue number in the final summary and PR body when creating a PR.
- Comment on the issue with the PR link after the PR is opened.
- If the issue turns out invalid or obsolete, stop and report that instead of forcing a patch.

## Memory Fields

When `/oss save` records issue-linked work, include:

- `issue_url`
- `issue_title`
- `issue_labels`
- `issue_status`
- `issue_selected_reason`
- `issue_source` (`claimed_existing` or `created_new`)
- `pr_url`, once a PR exists
- `next_action`

Example:

```yaml
issue_url: https://github.com/langchain-ai/langchain/issues/67890
issue_title: Add regression coverage for parser edge case
issue_labels:
  - tests
  - help wanted
issue_status: open
issue_source: claimed_existing
issue_selected_reason: Unassigned, no claim comments, small test fix, confirmed by maintainer.
```

## If No Good Issue Exists

If the repository has no suitable open issue and no verified problem is found for Path B:

- say so clearly
- explain what was checked
- ask whether the user wants to provide an issue URL, search a different area, or stop

Do not invent an issue or pretend a contribution is issue-backed.
