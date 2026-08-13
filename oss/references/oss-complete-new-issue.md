# `/oss --complete --new` — New Issue Path (Identify, File, Implement, PR)

## Purpose

Perform a complete end-to-end open-source contribution workflow for the **current Git repository only**.
This path is used when the user explicitly opts into creating **new work** — either filing a fresh issue from a discovered gap in the codebase, or implementing a brand-new feature.

**Trigger keywords:** `new`, `new feature`, `new issue`, `new work`, `--new`, `--create`.

**Non-negotiable rule:** The current Git repository (the repository containing the current working directory) is the **entire world** for this command. Do not inspect, search, compare, or open anything in any other repository.

---

## Required Skills (Load in Order)

1. `/Users/harshkashyap/.claude/skills/reader/SKILL.md` — for deep repo, docs, and architecture reading.
2. `/Users/harshkashyap/.claude/skills/brainstorm/SKILL.md` — for design decisions (mandatory for new feature work).
3. `/Users/harshkashyap/.claude/skills/git-pushing/SKILL.md` — for every Git operation.
4. `/Users/harshkashyap/.claude/skills/clean-slop/SKILL.md` — after writing code, comments, commit messages, PR prose.
5. `/Users/harshkashyap/.claude/skills/humanizer/SKILL.md` — for every GitHub maintainer-facing comment.

---

## Repository Scope (Highest Priority)

The current Git repository is the **only** repository in scope.

Every action applies exclusively to the current repository:
- Issue discovery (existing issues to avoid duplicates)
- Issue creation (the new issue itself)
- Architecture exploration
- Implementation
- Branch creation
- Commit creation
- Testing
- Documentation
- Pull Request creation
- Pull Request updates
- Code review
- CI verification
- Merge conflict resolution
- Review comment resolution
- Bot feedback resolution
- Final reporting

Do **NOT**:
- Inspect unrelated repositories
- Search GitHub for work outside the current repository
- Compare multiple repositories
- Switch repositories automatically
- Open issues in another repository
- Open PRs in another repository
- Review another repository's PRs
- Monitor another repository's CI
- Continue work from another repository
- Assume "tracked repositories" exist
- Aggregate work across repositories

If the user wants work performed in another repository, they must explicitly change repositories or specify a different repository. Stop and ask.

---

## Existing Branch / PR Detection

**Before doing anything:**
1. Determine the current branch: `git branch --show-current`
2. Determine whether the current branch already corresponds to an existing Pull Request:
   - `gh pr list --head <branch> --state all --json number,url,title`
3. If an existing PR exists:
   - Continue using it.
   - Update it as necessary.
   - Push additional commits to the same branch.
   - **Never** create duplicate PRs.
4. If no PR exists:
   - Continue normally.
   - **Never** create multiple PRs for the same logical work unless explicitly instructed.

---

## Phase 1 — Avoid Duplicates (Scan Existing Issues First)

Even on the new-issue path, **scan existing open and closed issues** first to avoid filing duplicates. New work is a fallback, not a default.

```bash
gh issue list --repo <owner>/<repo> --state all --limit 200 \
  --json number,title,labels,state,assignees,createdAt,updatedAt,comments,url
```

For every potential new contribution, search for:
- An open issue describing the same problem
- A closed issue (it might be `not planned`, `wontfix`, or already solved)
- Your own prior PRs/issues (`gh search issues --author @me`, `~/.oss-memory`)

If a matching issue exists:
- Resume that issue instead of filing a duplicate.
- Switch to `references/oss-complete-existing-issue.md` for the remainder of the workflow.

If no match exists, proceed to Phase 2.

**Stop condition:** Confirmed no duplicate issue exists.

---

## Phase 2 — Identify Genuinely Valuable New Work

Study the current repository. Understand:
- Architecture
- Recent PRs (last 30–90 days)
- Current roadmap (if any)
- TODOs in code (`rg "TODO|FIXME|XXX|HACK"`)
- Known limitations (closed-but-not-fixed issues, `wontfix`, `not planned`)
- Open discussions
- Existing feature gaps
- Documentation gaps
- Test gaps

Identify a contribution that is **genuinely valuable** to maintainers — not artificial, not busy-work.

### Preference Order for New Contributions
1. Small feature
2. Reliability improvement
3. Performance optimization
4. UX improvement
5. Missing capability
6. Developer tooling
7. Documentation

### Never Create
- Cosmetic issues
- Busy-work
- Artificial improvements
- Trivial refactors
- Issues solely to generate contributions

**Stop condition:** You have a concrete candidate contribution with clear motivation.

---

## Phase 3 — Design (Mandatory Brainstorm for New Features)

If the candidate is a **new feature**, run `/brainstorm` first to decide:
- Does this feature belong in the project?
- What is the smallest useful scope?
- Acceptance criteria
- Edge cases
- Test expectations
- API surface
- Backward compatibility

Do not implement until the brainstorm design is approved or the user explicitly tells you to skip questions and build the safest narrow version.

Read:
- `CONTRIBUTING.md`
- `README`
- Development documentation
- Coding standards
- Testing guidelines
- PR templates
- Issue templates
- Architecture documentation (if available)

Use `/reader` for any large files, directories, or docs.

Understand:
- Relevant modules
- Call flow
- Existing abstractions
- Design patterns
- Naming conventions
- Error handling
- Logging
- Testing strategy

Produce a concise implementation plan covering:
- Files affected
- Components affected
- API changes
- Data model changes
- Migration considerations
- Edge cases
- Failure scenarios
- Backward compatibility
- Performance implications

Prefer:
- Minimal scope
- Maximum value
- Low maintenance burden
- Consistency with existing code

**Stop condition:** Design is clear. Only begin implementation once this phase is complete.

---

## Phase 4 — File the New Issue

Create a detailed GitHub issue using `gh issue create` with `--body-file` (preferred over heredocs which can hang in agent shells).

The issue body MUST include:
- **Problem**
- **Motivation**
- **Background**
- **Current behavior**
- **Expected behavior**
- **Proposed solution**
- **Alternatives considered**
- **Scope**
- **Acceptance criteria**
- **Backward compatibility**
- **Risks** (if any)

After the issue is created, capture the issue number and URL.

Run the **Maintainer Voice Gate** and **Comment Gate** before creating the issue.

**Stop condition:** A new issue exists in the current repository with a known number.

Wait until the issue has been successfully created before beginning implementation.

### When `gh issue create` is blocked on the current repo

If `gh issue create` fails because the current repo has issues disabled, has no `upstream` remote, or any other blocker — do not try to file the issue on another repository. The new-issue path's scope rule is hard: the current Git repository is the entire world. Filing elsewhere breaks that constraint.

Instead, capture the issue motivation in a "Note on issue tracking" section of the PR body. The section should state:

- Why the issue could not be filed (issues disabled, no upstream, etc.).
- The motivation, design, and acceptance criteria that would have been in the issue body.
- A one-line forward-look: "If this is forwarded upstream, the maintainers may want to file a tracking issue first and link this PR to it."

This keeps the new-issue path complete: the motivation, design, and acceptance criteria still exist in writing, just in the PR body instead of a separate issue.

---

## Phase 5 — Implementation

Create a dedicated feature branch:
- Use `/git-pushing` for branch creation.
- Branch name: `fix/<area>-<short-topic>` or `feat/<area>-<short-topic>`.

### Requirements
- Follow repository conventions.
- Match existing code style.
- Keep changes focused.
- Prefer incremental improvements.
- Avoid unrelated refactoring.
- Avoid unnecessary abstraction.
- Avoid speculative generalization.
- Preserve backwards compatibility unless the issue explicitly requires otherwise.

Every change should be:
- Production ready
- Readable
- Well tested
- Maintainable
- Consistent with surrounding code

### Commit Strategy
Use multiple logical commits. Each commit represents one conceptual change.
Commit messages should be descriptive and follow repository conventions.

Use `/clean-slop` on commit messages before committing.

**Stop condition:** All planned changes are committed locally on the feature branch.

---

## Phase 6 — Verification

Before opening or updating a PR, run:
- Unit tests
- Integration tests (where applicable)
- End-to-end tests (where applicable)
- Linting
- Formatting
- Static analysis
- Type checking
- Build verification
- Example validation (if applicable)

If new functionality is introduced:
- Add tests.
- Update documentation.
- Update examples.
- Update migration notes if needed.

Fix every issue discovered before proceeding.

**Stop condition:** All local verification has passed and is documented (commands run + results).

---

## Phase 7 — Quality Pass

Run in order:
1. `/clean-slop` — remove AI-looking patterns from code, comments, docs, commit messages.
2. `/humanizer` — tighten maintainer-facing prose (issue body, PR description).
3. `/oss review` — run paranoid maintainer review against the diff.

Critically review every aspect of the contribution.

Improve:
- Code readability
- Simplicity
- Naming
- Architecture
- Error handling
- Documentation
- Comments
- Tests
- Commit messages
- PR description

Remove:
- Dead code
- Duplicate logic
- Temporary debugging
- Excessive comments
- Unnecessary complexity

Prefer the simplest correct solution.

**Stop condition:** All must-fix review findings have been addressed and re-verified.

---

## Phase 8 — Pull Request

Operate only on the current repository's Pull Request.

### If an Existing PR Already Exists for the Current Branch
- Update it.
- Refresh the description if needed.
- Ensure linked issue references remain accurate.
- Push additional commits.

### Otherwise
Create a new Pull Request following the repository's PR template exactly.

The PR should include:
- Clear title
- Motivation
- Problem statement
- Implementation summary
- Design decisions
- Testing performed
- Documentation updates
- Screenshots/videos (if applicable)
- Risks
- Future work (if relevant)

Link the new issue: `Fixes #<issue_number>`.

**Never** create duplicate PRs. **Never** open multiple PRs for the same work.

Run the **Git Gate** before pushing, the **Maintainer Voice Gate** plus **Comment Gate** before creating the PR or issue comment. Run the maintainer prose pipeline on all posted maintainer-facing text.

**Stop condition:** A PR exists on the current branch, references the new issue, and is pushable.

---

## Phase 9 — Maintenance

Run `/oss check` against the current repository's current PR only. Do not aggregate across repos.

Tasks:
- Address human review comments (in-thread, not on timeline)
- Resolve CodeRabbit feedback
- Resolve Dosu feedback
- Resolve reviewdog findings
- Resolve Dependabot suggestions where appropriate
- Address maintainer requests
- Update the branch if behind base
- Resolve merge conflicts
- Re-run tests, linting, formatting
- Verify CI
- Wait for required checks
- Ensure merge readiness

Always reply directly within review threads when appropriate. Avoid unnecessary timeline comments.

**Never** inspect, update, or comment on Pull Requests belonging to any other repository.

---

## Contribution Principles

Always prefer:
- High-impact work over low-impact work
- Existing issues over creating new ones
- Mergeable PRs over large rewrites
- Production-quality code over quick fixes
- Maintainable solutions over clever solutions
- Repository consistency over personal preference
- Genuine maintainer value over contribution activity

Never:
- File duplicate issues
- File low-value issues to generate activity
- Ignore contribution guidelines
- Break backwards compatibility without strong justification
- Introduce unnecessary abstractions
- Make unrelated refactors
- Skip the duplicate-scan (Phase 1)

Think like a long-term maintainer rather than a drive-by contributor.

---

## Completion Criteria

The workflow is complete only when one of the following is true:
- A high-quality Pull Request has been created or updated AND all local verification has passed.
- OR the repository has no genuinely valuable new-work opportunity after duplicate scan and architecture review, with documented reasoning explaining why no new contribution was appropriate.

---

## Final Report (Current Repository Only)

Generate a report only for the current repository.

| Item | Result |
|------|--------|
| Repository | |
| Issue created (new) | |
| Contribution type | |
| Branch | |
| Pull Request | |
| Files changed | |
| Commits made | |
| Tests executed | |
| Linting status | |
| Formatting status | |
| Type checking status | |
| CI status | |
| Review comments resolved | |
| Bot comments resolved | |
| Remaining blockers | |
| Next recommended action | |

Also include:
- Why this new contribution was selected
- Why no existing issue covered it (duplicate-scan summary)
- Expected impact on users
- Expected impact on maintainers
- Risks introduced (if any)
- Potential follow-up improvements suitable for future PRs

Do **NOT** mention or include any information from repositories other than the current Git repository.

---

## Quick Invocation

```
/oss --complete --new         # new issue / new feature path
/oss --complete new feature
/oss --complete new issue
/oss --complete new
```

For the **default existing-issue path**, use `/oss --complete` (no flag) and load `references/oss-complete-existing-issue.md` instead.