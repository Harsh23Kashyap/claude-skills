# `/oss --complete` — Default Path (Find and Work on Existing Issue)

## Purpose

Perform a complete end-to-end open-source contribution workflow for the **current Git repository only**.
The default path finds a **pre-existing open issue** that is unclaimed, valuable, and reasonably scoped, then implements, verifies, and opens (or updates) a PR for it.

**Non-negotiable rule:** The current Git repository (the repository containing the current working directory) is the **entire world** for this command. Do not inspect, search, compare, or open anything in any other repository.

---

## Required Skills (Load in Order)

1. `/Users/harshkashyap/.claude/skills/reader/SKILL.md` — for deep repo, issue, and PR reading.
2. `/Users/harshkashyap/.claude/skills/brainstorm/SKILL.md` — for design decisions on new feature work.
3. `/Users/harshkashyap/.claude/skills/git-pushing/SKILL.md` — for every Git operation.
4. `/Users/harshkashyap/.claude/skills/clean-slop/SKILL.md` — after writing code, comments, commit messages, PR prose.
5. `/Users/harshkashyap/.claude/skills/humanizer/SKILL.md` — for every GitHub maintainer-facing comment.

---

## Repository Scope (Highest Priority)

The current Git repository is the **only** repository in scope.

Every action applies exclusively to the current repository:
- Issue discovery
- Issue creation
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

## Phase 1 — Discover Work (Existing Issue Path)

Search the current repository's existing issues. **Default path = claim existing work, do not create new issues.**

```bash
gh issue list --repo <owner>/<repo> --state open --limit 100 \
  --json number,title,labels,assignees,createdAt,updatedAt,comments,url
```

### Selection Priority

Prefer issues that are:
- **Open**
- **Unassigned**
- **No indication someone is actively working** (no "I'll take this", "working on this", "on it", no linked PR from another contributor)
- **Fit into one reasonably sized PR**
- **Valuable to maintainers**

### Contribution Type Priority
1. Bugs
2. High-impact enhancements
3. Reliability improvements
4. Performance improvements
5. Developer Experience improvements
6. Tooling improvements
7. Documentation improvements

### For Every Candidate Issue, Evaluate
- Is it still relevant?
- Has someone already started work?
- Is there an open PR?
- Is it assigned?
- Is it effectively abandoned?
- Is another issue already solving the same problem?

### Never Work On
- Assigned issues
- Duplicate issues
- Issues with active contributors
- Issues already covered by an existing PR
- Large multi-month roadmap items
- Work explicitly marked as "help wanted later"

### Claim Before Coding
If repository contribution guidelines require claiming an issue first, claim it with a short humanized comment before beginning work:
- `I'd like to work on this. I'll open a PR shortly.`

Run the **Maintainer Voice Gate** and **Comment Gate** before posting the claim.

**Stop condition:** You have selected exactly one candidate issue, or you have a shortlist of 2–5 for the user to choose from (use `AskUserQuestion`).

If **no suitable existing issue exists**, STOP and tell the user. Do NOT fall through to creating a new issue — that is the `/oss --complete --new` path and the user must explicitly opt into it.

---

## Phase 2 — Design

Before writing code, read:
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

## Phase 3 — Implementation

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

## Phase 4 — Verification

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

## Phase 5 — Quality Pass

Run in order:
1. `/clean-slop` — remove AI-looking patterns from code, comments, docs, commit messages.
2. `/humanizer` — tighten maintainer-facing prose (issue claim, PR description).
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

## Phase 6 — Pull Request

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

Link the issue: `Fixes #<issue_number>`.

**Never** create duplicate PRs. **Never** open multiple PRs for the same work.

Run the **Git Gate** before pushing, the **Maintainer Voice Gate** plus **Comment Gate** before creating the PR or issue comment. Run the maintainer prose pipeline on all posted maintainer-facing text.

**Stop condition:** A PR exists on the current branch, references the issue, and is pushable.

---

## Phase 7 — Maintenance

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

Never:
- Work on claimed issues
- Duplicate existing work
- Ignore contribution guidelines
- Break backwards compatibility without strong justification
- Introduce unnecessary abstractions
- Make unrelated refactors
- Create low-value issues simply to generate activity

Think like a long-term maintainer rather than a drive-by contributor.

---

## Completion Criteria

The workflow is complete only when one of the following is true:
- A high-quality Pull Request has been created or updated AND all local verification has passed.
- OR the repository currently has no suitable existing contribution opportunity, with documented reasoning explaining why no contribution was appropriate. (Do NOT auto-create a new issue — refer the user to the `/oss --complete --new` path.)

---

## Final Report (Current Repository Only)

Generate a report only for the current repository.

| Item | Result |
|------|--------|
| Repository | |
| Issue selected (existing) | |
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
- Why this contribution was selected
- Expected impact on users
- Expected impact on maintainers
- Risks introduced (if any)
- Potential follow-up improvements suitable for future PRs

Do **NOT** mention or include any information from repositories other than the current Git repository.

---

## Quick Invocation

```
/oss --complete            # default path: existing issue
/oss --complete existing   # explicit: same path
/oss --complete claim      # alias
```

For the **new issue / new feature path**, use `/oss --complete --new` instead and load `references/oss-complete-new-issue.md`.