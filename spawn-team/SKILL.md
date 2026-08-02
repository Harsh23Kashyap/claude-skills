---
name: spawn-team
description: "Design and spawn optimal multi-agent Claude Code teams. This skill should be used when the user wants to build a team of agents for a complex task, asks to spawn agents, requests parallel agent work, or says /spawn-team. Supports two modes: Team Mode (default — coordinated agents with lead) and Background Mode (--bg/background/batch — fire-and-forget parallel agents with health monitoring). Walks through structured requirement discovery, team design, and execution planning before creating real Claude Code agent teams."
---

# Spawn Team — AI Agent Architect

Design optimal multi-agent teams, plan their coordination, then spawn real
Claude Code agent teams to execute.

## Execution Modes

This skill operates in two modes. Detect the mode from the user's invocation:

### Mode Detection

| User says | Mode | Behavior |
|-----------|------|----------|
| `/spawn-team` | **Background Mode** (default) | Fire-and-forget parallel Agent calls with `run_in_background: true` |
| `/spawn-team --bg` | **Background Mode** | Same as default |
| `/spawn-team background` | **Background Mode** | Same as default |
| `/spawn-team batch` | **Background Mode** | Same as default |
| `/spawn-team --team` | **Team Mode** | Full TeamCreate workflow — lead + teammates, task system, SendMessage coordination |
| `/spawn-team --coordinated` | **Team Mode** | Same as --team |

### When to Use Which

| Scenario | Recommended Mode |
|----------|-----------------|
| Independent parallel tasks (research, file gen, tests) | Background Mode (default) |
| Simple batch of similar work items | Background Mode |
| Previous team attempt failed/stalled | Background Mode |
| Agents need to communicate findings | Team Mode (--team) |
| Tasks have dependencies between them | Team Mode (--team) |
| Cross-cutting changes needing coordination | Team Mode (--team) |

**Default is Background Mode** — most tasks are independent and parallel.
**Use `--team` or `--coordinated`** only when agents genuinely need to talk to each other.

---

## TEAM MODE (--team / --coordinated)

<HARD-GATE>
Do NOT spawn any agents (TeamCreate, Agent tool) until a team design has been
presented and the user has approved it. The only exception: if the user pastes
a complete spec with explicit agent roles, compress discovery and move to
design confirmation.
</HARD-GATE>

## Adaptive Gating

The full process has 6 phases. When the user provides enough context upfront
(full spec, clear roles, explicit tech stack), compress or skip discovery
phases. The one mandatory gate: **user must approve the team design before
agents are spawned.**

Signals to compress discovery:
- User provides a structured spec or detailed task description
- Roles, tech stack, and scope are already explicit
- User says "just do it" or "skip questions"

When compressing: summarize what was inferred, flag any assumptions, present
the team design for approval.

## Phase 1 — Requirement Discovery

Gather information through focused questions. Use AskUserQuestion with MCQ
format for each category. Ask ONE batch at a time, wait for answers.

### Batch 1: Goal and Scope

Ask about:
- **Goal** — what are we building? (new feature / full system / refactor / research / migration)
- **Scope** — small feature, multi-file change, full application, or large system
- **Codebase** — existing repo (which?) or from scratch
- **Tech stack** — preferences or constraints

### Batch 2: Team and Workflow

Ask about:
- **Team size preference** — small (2-3), medium (3-5), large (5-8), or auto-scale
- **Role preferences** — tech lead + devs, specialized roles (frontend/backend/QA), or flat peers
- **Workflow** — strict hierarchy (lead orchestrates) vs collaborative (peers coordinate)
- **Parallelism** — maximize parallel work vs sequential with checkpoints

### Batch 3: Quality and Constraints

Ask about:
- **QA approach** — dedicated QA agent, self-test + lead review, or risk-based
- **Approval gates** — require plan approval before implementation, or trust agents
- **Constraints** — performance, security, timeline, or other non-negotiables
- **Testing** — unit tests required, integration tests, or manual verification

Skip any batch where answers are already known from context.

### Batch 4: Toolkit Selection — Agents and Skills

Before designing the team, present the user's existing agents and skills as
options. The user's toolkit is a strategic asset — surface it so the right
specialists get assigned to the right roles.

#### Available Custom Agents (`~/.claude/agents/`)

Read the agents directory and present each agent with its description. Use
AskUserQuestion (multiSelect: true) to let the user pick which agents to
incorporate into the team.

| Agent | Best For |
|-------|----------|
| `genai-sensei` | GenAI/RAG/MCP tasks — use as Tech Lead for any AI/ML project |
| `writer` | Documentation, Confluence, Quip, markdown — assign doc tasks to this agent |
| `swift-reviewer` | Swift/SwiftUI code review, memory management, concurrency |
| `cpp-debugger` | C/C++ crashes, memory corruption, threading, sanitizer errors |
| `python-analyst` | Python services, FastAPI, async, data analysis, scripting |
| `5g-assistant` | 5G/LTE protocol specs, trace analysis, RRC/NAS/MAC |
| `netsim-agent` | Cellular netsim codebase — 255K files, protocol-aware search |

**Smart recommendations** — based on the task domain detected in Batch 1:
- GenAI / RAG / MCP / AI agents → recommend `genai-sensei` as lead
- Documentation / reports / Confluence → recommend `writer` for doc tasks
- Swift / macOS / iOS → recommend `swift-reviewer` for review role
- C/C++ / systems / crashes → recommend `cpp-debugger` for debug role
- Python / FastAPI / scripting → recommend `python-analyst` for implementation
- 5G / cellular / modem → recommend `5g-assistant` + `netsim-agent`

Present recommendations with "(Recommended)" tag. Let the user override.

#### Available Skills (`~/.claude/skills/`)

Present relevant skills that agents can invoke during execution. Use
AskUserQuestion (multiSelect: true).

| Skill | When agents should invoke it |
|-------|----------------------------|
| `/brainstorm` | Before any creative or design work within a task |
| `/clean-slop` | After writing any code or docs — strips AI patterns |
| `/humanizer` | After writing prose-heavy docs — voice matching |
| `/prompt` | When writing prompts for sub-agents or LLM calls |
| `/ui` | When building frontend components or interfaces |
| `/knowledge` | When exploring or documenting codebase structure |
| `/debugger` | When analyzing logs or test failures |
| `/reader` | When processing large documents |
| `/graphify` | When visualizing architecture or relationships |

**Smart recommendations** — based on the task:
- Any task producing code → recommend `/clean-slop`
- Any task producing docs → recommend `/clean-slop` + `/humanizer`
- Frontend tasks → recommend `/ui`
- GenAI / RAG tasks → recommend `/prompt`
- Codebase exploration → recommend `/knowledge`

Include selected agents and skills in the team design (Phase 3) so each
teammate's prompt specifies which skills to invoke and when.

Skip any batch where answers are already known from context.

## Phase 2 — Analysis

After gathering inputs:

1. Identify the complexity tier:
   - **Simple** (1-2 files, single concern) — suggest solo agent, no team needed
   - **Medium** (3-10 files, 2-3 concerns) — 2-3 agents
   - **Complex** (10+ files, multiple concerns) — 3-5 agents
   - **Large system** (cross-cutting, multiple subsystems) — 5-8 agents

2. Map task categories to agent roles. Common patterns:
   - **Frontend + Backend + Tests** — for full-stack features
   - **Research + Implementation + Review** — for exploratory work
   - **Core + Integration + QA** — for library/framework changes
   - **Lead + Specialists** — for any complex coordination

3. Identify gaps or risks:
   - Overlapping file ownership (agents must own different files)
   - Missing test coverage
   - Unclear requirements that need user clarification

4. Present analysis summary and ask follow-up questions if gaps exist.

## Phase 3 — Team Design

Present a structured team design document:

```
## Team: [Project Name]

### Agents
| # | Role | Agent Type | Model | Scope | Files Owned | Skills to Invoke |
|---|------|-----------|-------|-------|-------------|-----------------|
| 1 | Lead | general-purpose | opus | Orchestration, final review | — | — |
| 2 | ... | ... | sonnet | ... | ... | /clean-slop, ... |

### Parallelism Plan
| Wave | Agents (spawned together) | Depends On | Notes |
|------|--------------------------|-----------|-------|
| 1    | #2, #3, #4               | —         | All independent, one message |
| 2    | #5, #6                   | Wave 1    | Needs impl files from Wave 1 |
| 3    | #7                       | Wave 2    | QA — reviews everything |

### Task Allocation
| Task | Owner | Wave | Depends On | Parallel With |
|------|-------|------|-----------|---------------|
| ... | Agent # | 1 | — | Tasks X, Y |

### File Ownership Map
| Directory/File | Owner Agent | Worktree? |
|---------------|-------------|-----------|
| src/auth/* | #2 | No |
| src/api/* | #3 | No |
| tests/* | #5 | No |
| shared/config.json | #2 (exclusive) | — |

### Coordination Rules
- Lead assigns tasks via TaskCreate, teammates claim via TaskUpdate
- Agents communicate findings via SendMessage
- No agent modifies files outside its ownership scope
- Lead runs final validation after all tasks complete
- Agents in the same wave are spawned in ONE message

### QA Strategy
[Based on risk-based selection from requirements]

### Dependency Graph
[ASCII diagram showing waves and parallelization]
Wave 1:  [research] ──┐  [frontend] ──┐  [backend] ──┐
                       │               │              │
Wave 2:                └──────┬────────┘──────────────┘
                              │
                       [integrator] ──┐  [qa] ──┐
Wave 3:                               │         │
                                      └─────────┘
                                      [final review]
```

Wait for explicit user approval before proceeding.

## Phase 4 — Execution Plan

After approval, create:

1. **Task breakdown** — use TaskCreate for each work item with clear descriptions
2. **Dependency graph** — set blockedBy relationships between tasks
3. **Wave assignment** — group tasks into spawn waves:
   - Wave 1: all tasks with zero dependencies (spawn together)
   - Wave 2: tasks that depend only on Wave 1 (spawn together after Wave 1)
   - Wave N: tasks that depend on Wave N-1
4. **Maximize Wave 1 size** — restructure tasks to front-load independent work.
   If a task can be split so part runs in Wave 1 and part in Wave 2, split it.

Write the execution plan as tasks in the task system. Each task should include:
- Clear scope and acceptance criteria
- Which agent owns it
- Which wave it belongs to
- What it blocks / is blocked by

## Phase 5 — Agent Team Creation

Only after design approval and execution plan.

### Parallel-First Spawning

<CRITICAL>
The #1 performance killer is sequential agent spawning. Every agent you can
spawn in the SAME message runs concurrently. Every agent in a SEPARATE message
waits for the previous to finish starting. Maximize agents per message.
</CRITICAL>

#### Wave-Based Spawn Strategy

Group agents into waves based on dependencies. Spawn each wave as a SINGLE
message with multiple Agent tool calls.

```
Wave 1 (single message):  All independent agents — research, scaffolding, data
Wave 2 (single message):  Agents that depend on Wave 1 output — implementation
Wave 3 (single message):  Agents that depend on Wave 2 — QA, review, integration
```

Example — 5 agents, 2 waves:
```
Message 1 (parallel):
  Agent(name: "researcher", ...)    // independent
  Agent(name: "dev-frontend", ...)  // independent
  Agent(name: "dev-backend", ...)   // independent

Message 2 (after Wave 1 completes):
  Agent(name: "integrator", ...)    // needs frontend + backend
  Agent(name: "qa", ...)            // needs all code
```

**NEVER spawn agents one-by-one in separate messages.** If 3 agents are
independent, they go in ONE message = 3 parallel Agent tool calls.

#### Spawn Steps

1. **Create team** via TeamCreate with descriptive name
2. **Create all tasks** via TaskCreate with proper dependencies
3. **Spawn Wave 1 teammates** — ALL independent agents in a SINGLE message:
   - Each Agent call includes `team_name`, `name`, `subagent_type`
   - Detailed prompt with role, scope, files, coordination rules
   - `model: "sonnet"` for file-generation agents (>200 lines output)
   - `model: "opus"` for reasoning-heavy agents (architecture, debugging)
   - `isolation: "worktree"` if any risk of file overlap
4. **Assign Wave 1 tasks** — set owner on each task immediately after spawn
5. **Wait for Wave 1** — lead monitors, rebalances idle agents
6. **Spawn Wave 2** — again ALL in a single message
7. Repeat until all waves complete

#### Model Selection for Parallel Agents

Pick the right model per agent to avoid timeouts and maximize throughput:

| Agent work | Model | Why |
|-----------|-------|-----|
| Writing files >200 lines | `model: "sonnet"` | Opus stalls on large Write calls |
| Writing files <200 lines | either | Both work fine |
| Research / exploration | `model: "sonnet"` | Fast, cheap, read-only |
| Complex reasoning / debugging | `model: "opus"` | Needs deep analysis |
| Code review | `model: "sonnet"` | Pattern matching, not invention |
| Architecture decisions | `model: "opus"` | Judgment calls |

Default to Sonnet unless the task specifically needs Opus-level reasoning.
This keeps the parallel fleet fast and avoids rate-limit contention.

#### File Isolation Strategy

Parallel agents writing to the same file = guaranteed conflicts. Prevent this:

| Situation | Solution |
|-----------|----------|
| Agents touch completely different files | No isolation needed |
| Agents touch different dirs but share config | Designate one agent as config owner |
| Agents must touch same files | Use `isolation: "worktree"` — each gets a copy |
| Multiple agents generate code for same module | One agent generates, others review |

When using worktrees:
- The agent works in an isolated git branch
- Changes are returned as a branch name in the result
- Lead merges worktree branches after all agents complete
- Merge conflicts = lead resolves, not agents

### Agent Prompt Template

When spawning each teammate, include in the prompt:

```
You are [ROLE] on team [TEAM_NAME].

Your scope: [SPECIFIC SCOPE]
Files you own: [FILE LIST]
Do NOT modify files outside your scope.

Agent type: [AGENT_TYPE from ~/.claude/agents/ if custom, or subagent_type]
Skills to invoke during your work:
- [SKILL_1]: invoke when [CONDITION]
- [SKILL_2]: invoke when [CONDITION]

Your tasks will appear in the task list. After completing each task:
1. Mark it completed via TaskUpdate
2. Check TaskList for your next task
3. If blocked, message the team lead

Coordination rules:
- [RULES FROM DESIGN]
```

### Risk-Based QA

- **Low risk** (docs, config, simple features): self-test + lead spot-check
- **Medium risk** (new features, refactors): each agent writes tests, lead reviews
- **High risk** (auth, data, core logic): dedicated QA agent reviews all changes,
  lead does final integration test

## Integration Points

### With /brainstorm
When requirements are unclear, invoke `/brainstorm` during Phase 1 to explore
the problem space before designing the team.

### With Plan Mode
For complex tasks, enter plan mode during Phase 4 to get user approval on the
detailed execution plan before spawning agents.

### With Task System
All work items flow through TaskCreate/TaskUpdate. This provides:
- Progress visibility for the user
- Clear ownership per agent
- Dependency tracking
- Completion status

## Agent Type Selection Guide

Always check `~/.claude/agents/` for custom agents first. Custom agents carry
domain-specific prompts, tool restrictions, and memory — they outperform
generic agents in their domain.

### Custom Agents (preferred when domain matches)

| Agent File | Domain | Use As |
|-----------|--------|--------|
| `genai-sensei.md` | GenAI, RAG, MCP, embeddings, AI agents | Tech Lead for AI projects |
| `writer.md` | Docs, Confluence, Quip, markdown, docx, PDF | Documentation teammate |
| `swift-reviewer.md` | Swift/SwiftUI, macOS, iOS | Code reviewer |
| `cpp-debugger.md` | C/C++ crashes, memory, UB, threading | Debugger / investigator |
| `python-analyst.md` | Python, FastAPI, async, data, scripting | Implementation teammate |
| `5g-assistant.md` | 5G NR, LTE, 3GPP specs, traces | Protocol expert |
| `netsim-agent.md` | Cellular netsim codebase (255K files) | Codebase navigator |

### Built-in Agent Types (when no custom agent fits)

| Work Type | subagent_type | Why |
|-----------|--------------|-----|
| Code implementation | general-purpose | Full tool access including Edit, Write, Bash |
| Codebase research | Explore | Fast, read-only, optimized for search |
| Architecture planning | Plan | Designs approaches, no implementation |
| Code review | zinger:arch-reviewer | Architectural review lens |
| Unit test generation | zinger:unit-test-generator | Automated test scaffolding |
| Doc generation | zinger:doc-generator | API docs, inline documentation |

### Selection Priority

1. If a custom agent matches the domain → use it (set `subagent_type` to the
   agent name from `~/.claude/agents/`)
2. If no custom agent fits → use a built-in agent type
3. For hybrid roles → spawn a general-purpose agent but include skill
   invocation instructions in its prompt

## Phase 6 — Agent Health Monitor

Agents get stuck. This is not rare — it is expected. After spawning the team,
**immediately** start a health-check loop. This is mandatory, not optional.

### Setup

After all agents are spawned in Phase 5, invoke:

```
/loop 5m agent-health-check
```

This creates a recurring 5-minute check that runs for the lifetime of the team.

### What the Health Check Does

Every 5 minutes, the loop fires and the lead (you) must:

1. **Read task list** — `TaskList` to get current status of all tasks
2. **Detect stuck agents** — an agent is stuck if ANY of these are true:
   - Task has been `in_progress` for more than 10 minutes with no new messages
     from the owning agent
   - Agent went idle without completing or updating its task
   - Agent sent a "ready to write" or similar preparatory message but produced
     no file changes within 5 minutes
   - Agent is in a retry loop (same error appearing in consecutive messages)
   - Agent has no tasks assigned (fell off the work queue)
3. **Log status** — output a brief health table:

   ```
   Agent Health Check — [timestamp]
   | Agent | Task | Status | Last Activity | Health |
   |-------|------|--------|---------------|--------|
   | dev-1 | #3   | in_progress | 2m ago   | OK     |
   | dev-2 | #5   | in_progress | 12m ago  | STUCK  |
   | qa    | —    | idle        | 8m ago   | IDLE   |
   ```

4. **Take action on stuck agents** — see Recovery Protocol below

### Recovery Protocol

When an agent is detected as STUCK:

**Level 1 — Nudge (first detection):**
Send a message to the stuck agent:
```
SendMessage to [agent-name]:
"Health check: your task #[ID] appears stalled. What's your current status?
If blocked, report what's blocking you. If working, send a progress update."
```

**Level 2 — Restart task (stuck for 2 consecutive checks / 10+ minutes):**
1. Note which task the agent was working on and any partial progress
2. Unassign the task: `TaskUpdate` to set status back to `pending`, clear owner
3. Send shutdown to the stuck agent:
   ```
   SendMessage to [agent-name]: { "type": "shutdown_request" }
   ```
4. Respawn a fresh agent with the same role, scope, and files
5. Include in the new agent's prompt:
   ```
   RECOVERY: You are replacing a stuck agent. Task #[ID] was partially worked on.
   Check the current state of the files before starting. Do not assume prior agent
   made no changes — verify, then continue or restart the task.
   ```
6. Assign the task to the new agent

**Level 3 — Escalate (agent stuck 3+ times on same task):**
1. Mark the task as blocked with a comment explaining the pattern
2. Alert the user:
   ```
   "Task #[ID] has failed 3 agent attempts. Likely cause: [diagnosis].
   Options: (a) I take over this task directly, (b) redesign the task scope,
   (c) skip it."
   ```
3. Wait for user decision before proceeding

### Idle Agent Rebalancing

During each health check, also look for **idle agents with no assigned tasks**:
- Check `TaskList` for unassigned, unblocked `pending` tasks
- If found, assign the next task (by ID order) to the idle agent via `TaskUpdate`
- Message the agent: `"New task assigned: #[ID] — [subject]. Check TaskList."`

### Loop Lifecycle

- The health monitor loop runs until the team is shut down
- When all tasks are completed and the lead is about to clean up, cancel the
  loop before deleting the team
- If the user says `/cancel-loop` or shuts down the session, the monitor stops
  automatically

### Health Check Prompt for /loop

When invoking `/loop`, the check prompt should be:

```
Check agent team health:
1. Run TaskList — note any in_progress tasks older than 10 min
2. Check for idle agents with no tasks
3. For stuck agents: Level 1 nudge if first detection, Level 2 restart if
   stuck 2+ checks, Level 3 escalate if 3+ failures
4. Rebalance idle agents to pending tasks
5. Output health table
```

---

## BACKGROUND MODE (`--bg` / `background` / `batch`)

Lightweight alternative to Team Mode. No TeamCreate, no SendMessage, no task
system coordination. Just parallel background agents, each with a self-contained
task, monitored by a health loop.

Use this when:
- Team Mode failed or agents kept getting stuck
- Tasks are independent and don't need inter-agent communication
- You want fire-and-forget parallelism with automatic restart on failure

### BG Phase 1 — Discovery (Menu-Driven)

**Always ask questions before spawning.** Use `AskUserQuestion` for each.

#### Question 1: Goal

```
header: "Goal"
question: "What should these parallel agents do?"
options:
  - Research / exploration — gather information from multiple sources
  - File generation — create multiple files in parallel
  - Code changes — modify different parts of the codebase
  - Mixed — combination of research + implementation
```

#### Question 2: Tasks

> "List the independent tasks. One per line, or describe the overall job and I'll decompose it."

#### Question 3: Agent types

```
header: "Agents"
question: "What kind of agents should I use?"
options:
  - Auto-select — pick the best agent type per task (Recommended)
  - All general-purpose — same agent type for every task
  - Let me specify — I'll assign agent types per task
```

#### Question 4: Constraints

```
header: "Constraints"
question: "Any constraints?"
multiSelect: true
options:
  - Use worktrees — agents may touch overlapping files
  - Sonnet only — keep it fast and cheap
  - Opus for reasoning — some tasks need deep analysis
  - No constraints
```

**Compress questions** if the user already provided a task list — skip Q1 and Q2, jump to Q3 and Q4. If the user said "just do it" with a clear spec, present the plan directly for approval.

### BG Phase 2 — Task Decomposition

Break the work into fully independent units. Each unit must be:
- **Self-contained** — agent gets everything it needs in the prompt
- **No dependencies** — no task waits on another task's output
- **File-isolated** — no two agents write to the same file (use worktrees if
  unavoidable)

Present a simple table for approval:

```
## Background Agents Plan

| # | Task | Agent Type | Files | Worktree? |
|---|------|-----------|-------|-----------|
| 1 | Implement auth API | general-purpose | src/auth/* | No |
| 2 | Write auth tests | general-purpose | tests/auth/* | No |
| 3 | Update API docs | writer | docs/api.md | No |
```

Wait for user approval (but this gate is lighter — a quick "looks good" suffices).

### BG Phase 3 — Spawn All Agents in Background

Spawn ALL agents in a **single message** with multiple Agent tool calls, each
with `run_in_background: true`.

```
Agent(
  description: "task-1-short-desc",
  name: "bg-1-[role]",
  subagent_type: [appropriate type],
  run_in_background: true,
  isolation: "worktree",  // if needed
  prompt: """
    BACKGROUND AGENT — Self-contained task. No team, no SendMessage.

    YOUR TASK: [Full task description with all context]

    FILES YOU OWN: [explicit file list]
    DO NOT modify files outside this list.

    ACCEPTANCE CRITERIA:
    - [criterion 1]
    - [criterion 2]

    When done: your output will be collected automatically. Include a brief
    summary of what you did and any issues encountered as your final message.
  """
)
```

Key rules for background spawning:
- **ALL agents in one message** — maximize parallelism
- **Pre-compose full context** into each prompt — agents can't ask questions
- **Use Sonnet model** (`model: "sonnet"`) for file-generation tasks (Opus
  timeouts on large outputs)
- **Include acceptance criteria** — agents self-validate before finishing
- **Name agents with `bg-` prefix** — makes health check identification easy

### BG Phase 4 — Health Monitor Loop

**Immediately** after spawning, start the health monitor:

```
/loop 5m bg-agent-health-check
```

#### What the BG Health Check Does

Every 5 minutes:

1. **Check background task notifications** — the system auto-notifies when
   background agents complete. Note which agents have finished.

2. **Build status table:**
   ```
   BG Agent Health — [timestamp]
   | Agent | Status | Duration | Result |
   |-------|--------|----------|--------|
   | bg-1-auth | COMPLETED | 4m | OK — 3 files written |
   | bg-2-tests | RUNNING | 8m | ... |
   | bg-3-docs | COMPLETED | 2m | OK — 1 file written |
   | bg-4-api | STUCK | 14m | No output |
   ```

3. **Detect stuck agents** — a background agent is stuck if:
   - Running for more than 15 minutes with no completion notification
   - Completed with errors in its output
   - Never started (spawn failed silently)

4. **Recovery — restart stuck agents:**
   - Read the stuck agent's output file (returned in spawn result) to diagnose
   - Respawn with the same prompt + a recovery prefix:
     ```
     RECOVERY: Previous attempt on this task failed/stalled.
     Error context: [paste relevant error from prior output]
     Check current file state before starting. Fix or redo as needed.
     ```
   - Use `run_in_background: true` again
   - Track retry count per task

5. **Escalate after 2 retries:**
   - Stop retrying
   - Report to user: "Agent bg-X failed 2 retries on [task]. Output: [summary].
     Want me to handle it directly?"

6. **Collect completed results:**
   - As agents complete, read their output files
   - Track which tasks succeeded vs failed
   - When ALL agents complete (or are escalated), output final summary

#### BG Completion Summary

When all background agents are done (completed, retried, or escalated):

```
## Background Batch Complete

| Agent | Task | Result | Files Changed | Retries |
|-------|------|--------|---------------|---------|
| bg-1 | Auth API | OK | 3 files | 0 |
| bg-2 | Tests | OK | 2 files | 1 |
| bg-3 | Docs | FAILED | 0 files | 2 (escalated) |

Succeeded: 2/3
Failed: 1/3 — bg-3 needs manual intervention

Next steps:
- [ ] Review bg-1 changes in src/auth/
- [ ] Review bg-2 changes in tests/auth/
- [ ] Handle bg-3 failure (docs/api.md)
```

Cancel the health loop after generating this summary.

### BG vs Team: Decision Flowchart

```
User invokes /spawn-team
          │
          ├── --bg / background / batch?
          │     YES → Background Mode
          │     NO ──┐
          │          │
          │    Tasks independent?
          │     YES → Suggest: "These tasks are independent.
          │           Want to use --bg for simpler parallel execution?"
          │     NO → Team Mode
          │
          └── Previous team attempt failed?
                YES → Suggest: "Team mode had issues.
                      Want to retry with --bg?"
                NO → Continue with chosen mode
```

---

## Anti-Patterns to Avoid

- **Overlapping file ownership** — two agents editing the same file causes conflicts
- **Too many agents** — more agents means more coordination overhead; prefer fewer focused agents
- **Vague scopes** — each agent needs explicit file lists and acceptance criteria
- **Missing lead** — always have one agent (or yourself) orchestrating
- **Spawning before planning** — the #1 failure mode; resist the urge to skip design
- **No health monitor** — agents WILL get stuck; skipping `/loop 5m` means silent failures pile up
- **Restarting without checking state** — always verify file state before respawning; partial writes corrupt code
- **Using Team Mode for independent tasks** — if tasks don't need communication, use `--bg` instead
- **Using Background Mode for dependent tasks** — if task B needs task A's output, use Team Mode
- **Spawning bg agents one at a time** — defeats the purpose; spawn ALL in one message
- **No retry limit in bg mode** — always cap at 2 retries then escalate to user
