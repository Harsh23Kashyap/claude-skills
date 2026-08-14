---
name: git-pushing
description: Run safe, practical Git workflows across setup, branching, history, recovery, and push flows. Use when the user asks for Git commands, troubleshooting, or commit-and-push automation.
disable-model-invocation: true
argument-hint: "[commit-message]"
---

# Git Push and Workflow Playbook

This skill covers daily Git work plus advanced recovery scenarios.
Use it as an execution guide, not just a command cheat sheet.

## 0) Pre-Flight (always, before any commit or push)

Run this block before staging anything. If any step fails, stop and ask.

```bash
git status                      # what changed?
git branch --show-current       # where am I?
git remote -v                   # what remotes exist?
git diff --stat HEAD            # how big is the change?
```

Then run the **secrets audit** on every file in `git status` (staged + unstaged + untracked):

- Any `.env` / `*.env` / `variables.env` / `credentials.*` / `*api*key*.json`?
- Any tracked file whose diff adds a literal `sk-...`, `AKIA...`, `ghp_...`, `xoxb-...`, `rl_...`, `lsv2_pt_...`, or a `@.*\.(edu|com)` email next to a credential?
- Any tracked file that the user has flagged "do not commit"?

If yes: stop, sanitize (replace real value with `""` or a placeholder), and confirm with the user before staging. Never commit-then-redact — that leaks the secret into git history. Add the pattern to `.gitignore` in the same commit so it cannot recur.

If `smart_commit.sh` hangs (no output for >30s on a heredoc commit, or `git commit` itself does not return), do **not** retry it. Kill the process and fall back to direct `git -c core.editor=true commit -m "header" -m "1. bullet"` — see section 4. The hang is caused by the shell wrapper around the heredoc; switching to `-m` flags bypasses it.

## Core Routing

- If user asks to **commit and push** AND the change set is well-bounded (≤3 directories, no untracked noise, no secrets):
  ```bash
  bash ~/.claude/skills/git-pushing/scripts/smart_commit.sh
  ```
- If user provides a commit header:
  ```bash
  bash ~/.claude/skills/git-pushing/scripts/smart_commit.sh "feat(scope): summary"
  ```
- For non-push Git help, use direct command sequences from this playbook.
- For multi-area changes, secrets-handling, or anything that touches `.gitignore`: skip `smart_commit.sh` and use direct `git add <file>` + `git -c core.editor=true commit -m ... -m ...` so each chunk is reviewable. See section 4.

## Safety Defaults

- Prefer safe variants first: `--force-with-lease` over `--force`, `revert` over history rewrites on shared branches.
- Before destructive commands (`reset --hard`, `clean -fd`, force push, sanitizing a tracked file with secrets), ask for explicit user confirmation.
- Use preview modes when available (`clean -n`, `diff`, `status`) before applying irreversible actions.
- For public/shared branches, prefer additive operations (`revert`, follow-up commits) over rewriting history.
- If conflict or uncertainty appears, stop and surface options before proceeding.

## Conventions Used in Commands

- `<branch>`: branch name like `feature/login`
- `<remote>`: usually `origin` or `upstream`
- `<sha>`: commit hash
- `<file>` / `<dir>`: path
- `<base>`: base branch, usually `main`

## 1) Repository Setup

Use for first-time repo setup, cloning, or fixing remote wiring.

```bash
git init
git clone <repo>
git clone --depth=1 <repo>
git remote -v
git remote add origin <url>
git remote remove origin
git remote set-url origin <url>
```

Handling:
- New local project: `git init`, create initial commit, then add remote.
- Existing remote project: prefer `git clone` to preserve history and config.
- Bandwidth-limited inspection: use `git clone --depth=1`, then deepen later if needed.

## 2) Checking Status

Use before any risky operation and before/after every change set.

```bash
git status
git status -s
git log
git log --oneline
git log --graph --all --decorate
git show
git diff
git diff --staged
```

Handling:
- `git status` answers what changed and what is staged.
- `git diff` answers unstaged changes; `git diff --staged` answers next commit content.
- `git log --graph --all --decorate` is best for branch/rebase diagnosis.

## 3) Staging Files

Use to control exactly what goes into a commit.

```bash
git add <file>
git add .
git add -A
git add -p
git restore --staged <file>
git reset HEAD <file>
```

Handling:
- Prefer `git add <file>` or `git add -p` for precise commits.
- Use `git add .` for intentional "commit everything in current tree" moments.
- If over-staged, unstage with `git restore --staged <file>`.

**Before staging anything, audit the untracked list.** These patterns are runtime artifacts, agent-local tooling, or developer-machine state — never commit them, even if the user says "push everything":

| Pattern | Why it's noise |
|---------|----------------|
| `.active_nerd_state` | Runtime pointer to the loaded nerd pack |
| `user_env.js` at the repo root | Mirrors the canonical `saved_states/<Nerd>/user_env.js` |
| `.claude/`, `.cursor/`, `.codex/` | Agent / editor tooling state |
| `AGENTS.md` if it references a local CLI not installed on every dev's machine | Pointers that won't work for others |
| `__pycache__/`, `*.pyc`, `node_modules/` | Build artifacts |
| `*.log`, `logs/` | Local server output |
| `historical_answer.json` | Per-developer chat history |
| `.env`, `*.env`, `variables.env` (with real keys) | API secrets |

If any of these show up as untracked, either add them to `.gitignore` (preferred — see section 0 ordering rule: update `.gitignore` **before** staging anything else) or skip them with `git add <other-files>`. Never `git add .` blindly when these are present.

**Scope-split rule.** If `git status` shows files spanning more than 3 distinct top-level directories (e.g. `customnerd-backend/` + `customnerd-website/` + `Documentation/` + `.gitignore`), split into separate commits. One commit = one concern. Use `git add <file-or-dir>` per chunk and verify with `git diff --cached --stat` before each `commit`.

## 4) Committing

Use small, single-purpose commits to simplify review and rollback.

```bash
git commit -m "message"
git commit
git commit --amend
git commit --amend --no-edit
git commit --fixup <sha>
```

Handling:
- Use `--amend` only for local/unpushed corrections unless user explicitly wants history rewrite.
- Use `--fixup` for clean autosquash workflows before merge.
- If commit hooks fail, fix issue and recommit; do not bypass hooks unless user asks.

**Body-format bullets that render correctly.** Multiple `-m` flags render as **separate paragraphs**, not a numbered list. To get real bullets in `git log`, use one of these patterns:

```bash
# Pattern A — temp file (most reliable)
cat > /tmp/commit_msg.txt <<'EOF'
feat(scope): one-line summary

1. First thing changed.
2. Second thing changed.
3. Third thing changed.
EOF
git commit -F /tmp/commit_msg.txt
rm /tmp/commit_msg.txt
```

```bash
# Pattern B — printf with explicit newlines (no shell heredoc hang)
git -c core.editor=true commit -m "$(printf 'feat(scope): one-line summary\n\n1. First thing changed.\n2. Second thing changed.')"
```

Pattern A is preferred when the message is >3 bullets or contains quotes/backticks. Pattern B is faster for one-liners but its heredoc wrapper occasionally hangs the shell — if `git commit` does not return within 30s, kill it and switch to Pattern A.

**Minimum commits by file count.** 3+ files → 2+ commits, 5+ → 3+, 10+ → 5+. Split by axis: directory/module, component type (model/service/view), or concern (logic/config/test). Only combine into one commit when: implementation + its direct test; a type definition + its sole consumer; a migration + the model change that needs it.

**Detect the repo's commit style before writing a message.** Run `git log -30 --pretty=format:"%s"` and match it (semantic `type: msg` / plain `Add X` / short `format, lint`) — do not default to conventional commits. For any change spanning 3+ files, print a **COMMIT PLAN** first (per-commit file list + one-line justification) and let the user veto before committing.

**Single-purpose rule, enforced.** One commit = one concern. If the staged diff spans more than one logical change (e.g. "telemetry module" + "frontend styling"), `git reset HEAD` and split. The diff for the commit you're about to make should be readable top-to-bottom in 30 seconds.

## 5) Branching

Use feature branches for all non-trivial work.

```bash
git branch <branch>
git switch <branch>
git switch -c <branch>
git branch -m <new-branch>
git branch -d <branch>
git branch -D <branch>
git branch
git branch -r
git branch -a
```

Handling:
- `git switch -c <branch>` is default for new work.
- Delete branch with `-d` only after merge; use `-D` only with explicit confirmation.
- Verify active branch before commit/push: `git branch --show-current`.

## 6) Pushing

Use after local branch is ready and up to date.

```bash
git push -u origin <branch>
git push
git push --all <remote>
git push --force
git push --force-with-lease
git push --tags
git push <remote> --delete <branch>
```

Use `--force-with-lease` by default. Use `--force` only with explicit confirmation.

Handling:
- First push of a branch: `git push -u origin <branch>`.
- Regular updates: `git push`.
- Rewritten history: `git push --force-with-lease` only after confirming branch ownership.
- Never force-push shared long-lived branches without explicit user approval.

## 7) Pulling

Use to sync local work with remote before push or integration.

```bash
git pull
git pull origin main
git pull --rebase
git fetch
git fetch --all
git fetch --prune
```

Handling:
- Default safe sync: `git fetch` then inspect, then merge/rebase intentionally.
- Cleaner history workflow: `git pull --rebase`.
- Use `--prune` regularly to remove deleted remote-tracking branches.

## 8) Merging

Use when combining branch histories.

```bash
git merge --ff-only <branch>
git merge <branch>
git merge --squash <branch> && git commit
git merge --no-ff <branch>
git merge --abort
git status
```

Conflict resolution: edit files, then `git add <file>` and continue merge/commit.

Handling:
- Enforce linear history: `--ff-only`.
- Preserve merge context: `--no-ff`.
- Compress feature into one commit: `--squash` then commit manually.
- If conflict is too large, abort and re-approach with rebase/cherry-pick.

## 9) Rebasing

Use to replay commits on top of a new base and keep history linear.

```bash
git rebase main
git rebase -i HEAD~N
git rebase --continue
git rebase --skip
git rebase --abort
git rebase main <branch>
git rebase --onto <new-base> <old-base> <branch>
```

Avoid rebasing shared/public branch history unless the team agrees.

Handling:
- Standard update: `git fetch origin && git rebase origin/main`.
- Cleanup before PR: `git rebase -i HEAD~N`.
- Conflict flow: resolve files -> `git add` -> `git rebase --continue`.
- If rebase direction is wrong, abort immediately and restart cleanly.

## 10) Cherry Picking

Use to copy specific commits without merging full branch history.

```bash
git cherry-pick <sha>
git cherry-pick <sha1> <sha2>
git cherry-pick --continue
git cherry-pick --abort
git cherry-pick --skip
```

Handling:
- Best for hotfix backports and selecting isolated commits.
- Avoid for long commit chains where merge/rebase is cleaner.
- After conflict, continue only once all conflict markers are removed.

## 11) Reset

- Soft: keep changes staged.
  ```bash
  git reset --soft HEAD~1
  ```
- Mixed (default): keep changes unstaged.
  ```bash
  git reset --mixed HEAD~1
  ```
- Hard: discard local changes.
  ```bash
  git reset --hard HEAD~1
  ```

Examples:
```bash
git reset --soft HEAD~1
git reset --hard <sha>
git reset HEAD <file>
```

Handling:
- `--soft`: rewrite commit boundary but keep index.
- `--mixed`: uncommit while keeping working changes.
- `--hard`: destructive; confirm explicitly and ensure recover path (`reflog`) is acceptable.

## 12) Restore

Use for file-level recovery without branch-level history edits.

```bash
git restore <file>
git restore --staged <file>
git restore <dir>
git restore --source <sha> <file>
```

Handling:
- Undo working tree changes: `git restore <file>`.
- Unstage only: `git restore --staged <file>`.
- Recover old file state from history: `--source <sha>`.

## 13) Revert

Creates a new commit that undoes a prior commit; safest for already-pushed history.

```bash
git revert <sha>
git revert HEAD
```

Handling:
- Shared branch rollback should default to `revert`, not `reset`.
- Revert merge commits with `git revert -m 1 <merge-sha>` when needed.
- If revert conflicts, resolve and continue like normal merge conflict flow.

## 14) Stashing

Use for temporary context switches without committing partial work.

```bash
git stash
git stash push -m "message"
git stash list
git stash apply stash@{0}
git stash pop
git stash drop stash@{0}
git stash clear
```

Handling:
- Use named stashes for clarity: `git stash push -m "wip: feature-x"`.
- `apply` keeps stash entry; `pop` applies and removes.
- Avoid `stash clear` unless user explicitly wants full removal.

## 15) Tags

Use for releases, milestones, and immutable references.

```bash
git tag <tag>
git tag -a <tag> -m "release notes"
git tag
git push --tags
git tag -d <tag>
git push origin :refs/tags/<tag>
```

Handling:
- Prefer annotated tags for releases.
- Push tags explicitly (`git push --tags`) when publishing release markers.
- Delete local and remote tags together when correcting mistakes.

## 16) Fork Workflow

Use for open-source contribution where write access is unavailable on upstream.

```bash
git clone <your-fork-url>
git remote add upstream <upstream-url>
git fetch upstream
git switch -c <branch>
git add .
git commit -m "message"
git push -u origin <branch>
```

Then open a PR from fork branch to upstream base branch.

Sync fork:
```bash
git checkout main
git fetch upstream
git rebase upstream/main
git push origin main
```

Handling:
- `origin` should be your fork; `upstream` should be source repository.
- Branch from updated `main`, not stale local state.
- Keep fork synced regularly to reduce conflict depth in PRs.
- Use branch names that encode intent and area: `fix/time-utils-edgecases`, `feat/parser-x`.
- Keep commits reviewable (small logical chunks), especially for OSS maintainers.
- If maintainer requires labels/workflows (for example `ci`), add a polite PR comment request.

Open-source setup checklist:
```bash
git remote -v
git fetch upstream
git checkout main
git rebase upstream/main
git push origin main
git switch -c <topic-branch>
```

## 17) Pull Requests

Use for feature delivery with code review and CI.

```bash
git checkout main
git pull origin main
git switch -c <feature-branch>
# develop
git add .
git commit -m "message"
git push -u origin <feature-branch>
gh pr create --fill
# after merge
git branch -d <feature-branch>
```

Handling:
- Keep PRs small and focused; one concern per branch.
- Rebase branch on latest base before final review when policy requires.
- After merge, clean up local/remote feature branches.
- In OSS repos, include a problem statement, root cause, fix strategy, and regression tests.
- If checks are skipped due to missing label or policy gates, request required labels clearly.
- Respond to bot and maintainer feedback with explicit "addressed in commit `<sha>`" updates.

Open-source PR lifecycle (recommended):

1) Prepare branch from fresh upstream base.
```bash
git fetch upstream
git checkout main
git rebase upstream/main
git switch -c <topic-branch>
```
2) Implement + test locally, then push.
```bash
git add -A
git commit -m "fix(scope): concise summary"
git push -u origin <topic-branch>
```
3) Open PR with structured description.
- What problem it solves
- Why old behavior was incorrect
- What changed
- How it was tested (include edge-case tests)
4) Monitor review + checks.
```bash
gh pr checks <pr-number>
gh pr view <pr-number> --comments
```
5) Handle review feedback.
- Make focused follow-up commits (avoid mixing unrelated changes).
- Reply on thread after push with what changed and where.
6) Handle CI gating requirements.
- If required labels are maintainer-only, post a concise request comment.
- Re-run or wait for required workflows after label is applied.
7) Final merge readiness.
- Ensure no conflicts with base branch.
- Ensure required checks pass (or are explicitly acknowledged by maintainers).
- Keep branch history clean if project asks for rebase/squash.

Suggested maintainer-facing comment templates:
- CI label request:
  - "Could a maintainer add the `ci` label so full workflows run on this PR?"
- Review follow-up:
  - "Addressed in `<sha>`: made fallback assertions deterministic by monkeypatching timestamp source."

## 18) Merge Conflicts

Common conflict sources: `pull`, `merge`, `rebase`, `cherry-pick`.

```bash
git status
# resolve files manually
git add <resolved-files>
git merge --continue
git rebase --continue
git cherry-pick --continue
git merge --abort
git rebase --abort
git cherry-pick --abort
```

Handling:
- Do not continue until all conflict markers are removed.
- Re-run tests after conflict resolution before final continue/push.
- If too risky, abort and choose a cleaner integration strategy.

## 19) Undo Mistakes

```bash
git reset --soft HEAD~1
git revert <sha>
git restore --staged <file>
git clean -f <file>
git restore <file>
git reflog
git reset --hard <reflog-sha>
```

Handling:
- Prefer least destructive undo first (restore/revert > reset).
- For pushed errors, use `revert`.
- For local mistakes, use `reflog` as recovery safety net.

## 20) Cleaning Repository

```bash
git clean -n
git clean -f
git clean -fd
git clean -fx
```

Always run `git clean -n` first.

Handling:
- `-f`: remove untracked files.
- `-fd`: include untracked directories.
- `-fx`: also remove ignored files (most destructive); require explicit confirmation.

## 21) Ignore Files

- Project ignore: `.gitignore`
- Global ignore:
  ```bash
  git config --global core.excludesfile ~/.gitignore_global
  ```
- Stop tracking existing file:
  ```bash
  git rm --cached <file>
  ```

Handling:
- Update `.gitignore` before removing cached tracking.
- Commit ignore changes with cache removal in same commit for clarity.
- Use global ignore for machine-local files only.

## 22) Viewing History

Use for release audit, debugging, and change attribution.

```bash
git log
git log --graph --oneline --decorate --all
git log --oneline
git log --author="name"
git log --since="yesterday"
git log <sha1>..<sha2>
```

Handling:
- Use graph view to understand branch divergence.
- Use author and since filters for scoped investigation.
- Use range logs to review what will merge between branches.

## 23) Finding Changes

Use when you know symptom/text but not commit hash.

```bash
git log -- <file>
git blame <file>
git log --grep="keyword"
git log -S "exact_code_text"
git log -G "regex_pattern"
```

Handling:
- `blame` tracks line ownership and timing.
- `-S` finds exact string add/remove.
- `-G` finds pattern-based changes.

## 24) Working with Remotes

Use to manage remote endpoints and data flow.

```bash
git remote -v
git remote add <name> <url>
git remote rename <old> <new>
git remote remove <name>
git fetch <name>
git push <name> <branch>
```

Handling:
- Confirm remote names before push to avoid pushing to wrong repo.
- Use explicit remote names in scripts/automation.
- Rename remotes when ownership changes to preserve clarity.

## 25) Multiple Remotes

Example:
- `origin` (your fork)
- `upstream` (source repo)
- `backup` (secondary mirror)

Useful commands:
```bash
git remote -v
git fetch --all
git push backup --all
```

Handling:
- Push code reviews to `origin`, consume updates from `upstream`, mirror to `backup`.
- Avoid accidental pushes to `upstream` when permission is limited.
- Use `git remote -v` before release pushes.

## 26) Detached HEAD

```bash
git checkout <sha>
git log --oneline -n 20
git switch -c rescue/<name>
```

Create a branch before committing if you want to keep detached work.

Handling:
- Detached HEAD is valid for inspection/testing.
- Any commit made detached should be anchored with a new branch immediately.

## 27) Git Bisect

```bash
git bisect start
git bisect bad
git bisect good <known-good-sha>
# run tests on selected revision, then mark:
git bisect good
git bisect bad
git bisect reset
```

Handling:
- Mark known good and bad points accurately; wrong marks waste time.
- Use scriptable test command for speed in large repos.
- Always finish with `git bisect reset`.

## 28) Reflog Recovery

```bash
git reflog
git checkout -b recover/<name> <reflog-sha>
git reset --hard <reflog-sha>
```

Use this for bad reset/rebase, lost commits, or deleted branch recovery.

Handling:
- Prefer creating a recovery branch before hard resets.
- Reflog is local; recover quickly before gc prunes unreachable commits.

## 29) Squashing Commits

```bash
git rebase -i HEAD~N
git rebase -i --autosquash HEAD~N
```

PR squash merge is usually done in GitHub UI.

Handling:
- Use autosquash when fixup commits exist.
- Re-run tests after squashing to ensure no accidental drop of changes.
- Avoid squashing shared branch history without coordination.

## 30) Worktrees

```bash
git worktree add ../repo-feature <branch>
git worktree list
git worktree remove ../repo-feature
```

Handling:
- Use worktrees for parallel branch work without stashing.
- Prune stale entries with `git worktree prune` when paths move/delete.

## 31) Submodules

```bash
git submodule add <repo-url> <path>
git clone --recurse-submodules <repo>
git submodule update --init --recursive
git submodule update --remote --merge
git rm -f <path-to-submodule>
```

Handling:
- Clone with `--recurse-submodules` to avoid missing nested dependencies.
- Update recursively in CI/build scripts when submodules are used.
- Removing submodules requires index + config cleanup in some repos.

## 32) Git Hooks

- Hook location: `.git/hooks/`
- Common hooks: `pre-commit`, `commit-msg`, `pre-push`, `post-merge`
- Make executable:
  ```bash
  chmod +x .git/hooks/pre-commit
  ```

Handling:
- Use hooks for policy enforcement (format, lint, commit message).
- Keep hooks fast and deterministic to avoid developer friction.
- Store shared hooks in repo templates/tooling when possible.

## 33) Large File Handling (Git LFS)

```bash
git lfs install
git lfs track "*.psd"
git add .gitattributes
git add <large-file>
git commit -m "track large files with lfs"
git push
git lfs pull
```

Handling:
- Track patterns before first large-file commit.
- Ensure all contributors/CI have `git lfs install`.
- Do not mix plain Git and LFS tracking for same file pattern.

## 34) Common Team Workflows

- Feature Branch Workflow
- Git Flow
- GitHub Flow
- GitLab Flow
- Trunk-Based Development

Pick one based on release cadence, team size, and branching policy.

Handling:
- Small team/high deploy frequency: GitHub Flow or Trunk-Based.
- Strict release trains: Git Flow.
- OSS-first fork model: GitLab/GitHub Flow with upstream sync discipline.
- For OSS, default to fork + feature-branch + PR + maintainer merge.
- Expect bot-assisted review and policy-driven CI triggers (labels, branch protection, required checks).
- Prefer additive, audit-friendly changes with test evidence in PR description.

## 35) Daily Developer Workflow

```text
pull latest
-> create feature branch
-> code
-> git status
-> git add
-> git commit
-> git pull --rebase
-> resolve conflicts
-> git push
-> open PR
-> address review comments
-> merge
-> delete branch
```

Handling:
- Start each day by syncing base branch.
- Rebase before push to reduce noisy merge commits when policy expects linear history.
- End cycle by deleting merged branches to keep repo clean.

## 36) Common Interview Scenarios

Be ready to explain and compare:
- merge vs rebase
- rebase vs cherry-pick
- reset vs revert
- fetch vs pull
- origin vs upstream
- fork vs clone
- soft vs mixed vs hard reset
- squash vs merge commit
- fast-forward vs three-way merge
- stash vs commit
- gitignore vs assume-unchanged
- detached HEAD handling
- reflog recovery
- force push vs `--force-with-lease`
- interactive rebase
- merge conflict resolution
- recovering deleted commits
- cherry-picking hotfixes
- syncing a fork
- undoing accidental commits
- tags and releases

Handling:
- Always answer with "when to use", "trade-offs", and "risk" framing.
- For reset/revert and merge/rebase, include shared-history implications.

## Commit Message Rules (when using `smart_commit.sh`)

- No AI attribution footers. No `Co-Authored-By:` lines — including fake ones with a placeholder email like `<harsh@example.com>`. If a human co-authored the work, they add that line themselves; never add it on their behalf.
- Header format: `type(scope): one-line summary`.
- Body format: numbered bullets (`1.`, `2.`, `3.`).
- Keep language direct and plain.

## Decision Matrix (Quick Routing)

- Need to undo pushed commit: `git revert`.
- Need to undo local unpushed commit: `git reset --soft` or `--mixed`.
- Need one commit from another branch: `git cherry-pick`.
- Need clean linear history before PR: `git rebase -i`.
- Need safe force update: `git push --force-with-lease`.
- Need recover from bad reset/rebase: `git reflog` -> recovery branch -> reset/restore.



