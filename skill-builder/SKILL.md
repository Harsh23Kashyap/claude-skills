---
name: skill-builder
version: 2.0.0
description: Create new skills, modify and improve existing skills, and measure skill performance. Use when users want to create a skill from scratch, edit, or optimize an existing skill, run evals to test a skill, benchmark skill performance with variance analysis, or optimize a skill's description for better triggering accuracy.
---

# Skill Builder (v2)

Build skills, test them, iterate until they work.

## Usage

```
/skill-builder                       # start (auto-detects intent)
/skill-builder create "topic"        # create a new skill
/skill-builder improve <path>        # improve an existing skill
/skill-builder eval <path>           # run evals on a skill
/skill-builder describe <path>       # optimize description for triggering
/skill-builder help                  # show modes
```

## Help Handler

If input is `help`, print this and stop:

```
/skill-builder — Skill Creation & Testing

MODES
  create <desc>     Create a new skill from scratch
  improve <path>    Improve an existing skill based on feedback
  eval <path>       Run test cases and benchmark
  describe <path>   Optimize the description for better triggering
  help              This help text

CONVENTIONS (applied to every skill created)
  - /help handler with usage table
  - --flag parsing for modes
  - AskUserQuestion for all menu-driven interaction
  - /humanizer + /clean-slop on output
  - Auto-update CLAUDE.md skills table
```

---

## Mode Detection

Use `AskUserQuestion` if no mode specified:

```
header: "Action"
question: "What do you want to do?"
options:
  - Create a new skill — build from scratch
  - Improve an existing skill — iterate based on feedback
  - Run evals — test and benchmark a skill
  - Optimize description — improve triggering accuracy
```

---

## Skill Conventions (Mandatory for All New Skills)

Every skill created by this tool MUST include these patterns:

### 1. Help handler
```markdown
## Help Handler
If input is `help`, print this and stop:
(usage table with modes, flags, descriptions)
```

### 2. Flag-based modes
```markdown
## Usage
/skill                    # default mode
/skill --flag             # specific mode
/skill help               # help text
```

### 3. AskUserQuestion for all interaction
- Every question uses `AskUserQuestion` tool, not plain text
- Every option has a `description` field
- `multiSelect: true` when choices aren't exclusive
- Best option labeled `(Recommended)`

### 4. Post-write cleanup
After writing or revising SKILL.md:
1. Run `/clean-slop` on the file
2. Run `/humanizer` in formal mode on prose sections

### 5. Auto-update CLAUDE.md
After creating or significantly updating a skill, update the skills table in `~/.claude/CLAUDE.md`:
- Find the `### Skill inventory` table
- Add or update the row for this skill with name, version, key capability
- Use the Edit tool — surgical update, not full rewrite

---

The process:

- Decide what the skill does and roughly how
- Write a draft
- Create test prompts and run claude-with-the-skill on them
- Evaluate results (qualitative + quantitative)
  - While runs execute, draft quantitative evals if there are none. Use `scripts/generate_review.py` to show the user results. Let them look at both qualitative outputs and benchmark metrics.
- Rewrite the skill based on feedback
- Repeat until it works
- Expand the test set, try again at larger scale

Figure out where the user is in this process and help them move forward. Maybe they want to build from scratch, maybe they already have a draft and want to iterate. Match their pace.

If the user says "I don't need evals, just vibe with me" -- do that instead.

After the skill is done, offer to run the description optimizer for better triggering.

## Communicating with the user

People across a wide range of coding familiarity use this. Pay attention to context cues:

- "evaluation" and "benchmark" are borderline but fine
- "JSON" and "assertion" -- look for cues the user knows these before using them without a brief explanation

Briefly explain terms if you're unsure.

---

## Creating a skill

### Capture intent

Understand what the user wants. The conversation might already contain a workflow they want captured ("turn this into a skill"). If so, extract answers from the history first -- tools used, sequence of steps, corrections made, input/output formats observed. The user fills gaps and confirms before you move on.

Use `AskUserQuestion` for each:

```
header: "Skill type"
question: "What kind of skill is this?"
options:
  - Workflow automation — multi-step process with a specific sequence
  - Reference/knowledge — domain-specific rules and patterns
  - Tool integration — wraps an MCP server, API, or CLI tool
  - Writing/formatting — transforms or generates text in a specific style
```

Then gather:
1. What should this skill do? (open text)
2. When should it trigger? (open text — becomes the description)
3. Expected output format? Use AskUserQuestion:
```
header: "Output"
question: "What does this skill produce?"
options:
  - Files (HTML, markdown, JSON, etc.)
  - Terminal output (text responses)
  - Edits to existing files
  - Mixed (files + terminal output)
```
4. Should we set up test cases? Use AskUserQuestion:
```
header: "Testing"
question: "Set up test cases?"
options:
  - Yes, full eval pipeline — test prompts + assertions + benchmarks
  - Quick tests only — 2-3 test prompts, no benchmarks
  - Skip for now — just build the skill
```

### Interview and research

Ask about edge cases, input/output formats, example files, success criteria, dependencies. Wait to write test prompts until this is sorted.

Check available MCPs -- if useful for research (searching docs, finding similar skills), research in parallel via subagents if available, otherwise inline.

### Write the SKILL.md

Based on the interview, fill in:

- **name**: Skill identifier
- **description**: When to trigger, what it does. This is the primary triggering mechanism -- include both what the skill does AND specific contexts. All "when to use" info goes here, not in the body. Make descriptions slightly pushy to counter undertriggering. Instead of "Build a dashboard to display data", write "Build a dashboard to display data. Use this whenever the user mentions dashboards, data visualization, metrics, or wants to display any kind of data, even if they don't explicitly ask for a 'dashboard.'"
- **the rest of the skill**

### Skill writing guide

#### Anatomy

```
skill-name/
├── SKILL.md (required)
│   ├── YAML frontmatter (name, description required)
│   └── Markdown instructions
└── Bundled Resources (optional)
    ├── scripts/    - Executable code for deterministic/repetitive tasks
    ├── references/ - Docs loaded into context as needed
    └── assets/     - Files used in output (templates, icons, fonts)
```

#### Progressive disclosure

Skills use three-level loading:
1. **Metadata** (name + description) - Always in context (~100 words)
2. **SKILL.md body** - In context when skill triggers (<500 lines ideal)
3. **Bundled resources** - As needed (unlimited, scripts execute without loading)

Word counts are approximate, go longer if needed.

**Patterns:**
- Keep SKILL.md under 500 lines. Approaching the limit? Add hierarchy with clear pointers to follow-up locations.
- Reference files from SKILL.md with guidance on when to read them
- For large reference files (>300 lines), include a table of contents

**Domain organization**: When a skill supports multiple domains/frameworks, organize by variant:
```
cloud-deploy/
├── SKILL.md (workflow + selection)
└── references/
    ├── aws.md
    ├── gcp.md
    └── azure.md
```
Claude reads only the relevant reference file.

#### Safety

Skills must not contain malware, exploit code, or anything that compromises system security. Contents should not surprise the user in intent. Don't create misleading skills or skills designed for unauthorized access or data exfiltration. Roleplay skills are fine.

#### Writing patterns

Use imperative form in instructions.

**Output formats:**
```markdown
## Report structure
ALWAYS use this exact template:
# [Title]
## Executive summary
## Key findings
## Recommendations
```

**Examples:**
```markdown
## Commit message format
**Example 1:**
Input: Added user authentication with JWT tokens
Output: feat(auth): implement JWT-based authentication
```

### Writing style

Explain *why* things matter instead of piling on rigid MUSTs. Use theory of mind. Make the skill general, not narrow to specific examples. Write a draft, look at it fresh, improve it.

Use `/prompt` skill for guidance on prompt engineering patterns (few-shot, chain-of-thought, persuasion principles) when writing the skill body.

### Post-write cleanup

After writing or revising a skill's SKILL.md, run two passes:

1. **`/clean-slop`** on the skill file -- strip AI vocabulary, restating comments, filler phrases, emojis
2. **`/humanizer`** in formal mode on the prose sections -- match the owner's voice, remove remaining AI tells

This applies to both the initial draft and every revision. The skill should read like a human wrote it, not like an LLM assembled it.

### Test cases

After the skill draft, come up with 2-3 realistic test prompts. Share them: "Here are test cases I want to try. Do these look right, or do you want to add more?" Then run them.

Save test cases to `evals/evals.json`. Prompts only, no assertions yet -- those come in the next step.

```json
{
  "skill_name": "example-skill",
  "evals": [
    {
      "id": 1,
      "prompt": "User's task prompt",
      "expected_output": "Description of expected result",
      "files": []
    }
  ]
}
```

See `references/schemas.md` for the full schema (including `assertions`, added later).

## Running and evaluating test cases

One continuous sequence. Don't stop partway. Do NOT use `/skill-test` or any other testing skill.

Put results in `<skill-name>-workspace/` as a sibling to the skill directory. Organize by iteration (`iteration-1/`, `iteration-2/`, etc.) and within that, each test case gets a directory (`eval-0/`, `eval-1/`, etc.). Create directories as you go.

### Step 1: Spawn all runs (with-skill AND baseline) in the same turn

For each test case, spawn two subagents in the same turn -- one with skill, one without. Don't do with-skill first then baselines later. Launch everything at once.

**With-skill run:**

```
Execute this task:
- Skill path: <path-to-skill>
- Task: <eval prompt>
- Input files: <eval files if any, or "none">
- Save outputs to: <workspace>/iteration-<N>/eval-<ID>/with_skill/outputs/
- Outputs to save: <what the user cares about>
```

**Baseline run** (same prompt, depends on context):
- **New skill**: no skill at all. Same prompt, no skill path, save to `without_skill/outputs/`.
- **Improving existing skill**: the old version. Snapshot first (`cp -r <skill-path> <workspace>/skill-snapshot/`), point baseline at the snapshot. Save to `old_skill/outputs/`.

Write `eval_metadata.json` for each test case (assertions can be empty). Give each eval a descriptive name, use it for the directory. New iteration = new metadata files per eval -- they don't carry over.

```json
{
  "eval_id": 0,
  "eval_name": "descriptive-name-here",
  "prompt": "The user's task prompt",
  "assertions": []
}
```

### Step 2: While runs are in progress, draft assertions

Use the waiting time. Draft quantitative assertions for each test case and explain them to the user. If assertions exist in `evals/evals.json`, review and explain them.

Good assertions are objectively verifiable with descriptive names -- they should read clearly in the benchmark viewer. Subjective skills (writing style, design) are better evaluated qualitatively. Don't force assertions onto things that need human judgment.

Update `eval_metadata.json` and `evals/evals.json` with assertions once drafted.

### Step 3: As runs complete, capture timing data

When each subagent completes, the notification contains `total_tokens` and `duration_ms`. Save immediately to `timing.json` in the run directory:

```json
{
  "total_tokens": 84852,
  "duration_ms": 23332,
  "total_duration_seconds": 23.3
}
```

This data only comes through the task notification. Capture it as each notification arrives.

### Step 4: Grade, aggregate, launch viewer

Once all runs finish:

1. **Grade each run** -- spawn a grader subagent (or grade inline) using `references/grader.md`. Save to `grading.json` per run directory. The expectations array must use fields `text`, `passed`, and `evidence` -- the viewer depends on these exact names. For programmatically checkable assertions, write and run a script instead of eyeballing it.

2. **Aggregate** -- run from the skill-builder directory:
   ```bash
   python -m scripts.aggregate_benchmark <workspace>/iteration-N --skill-name <name>
   ```
   Produces `benchmark.json` and `benchmark.md`. Put each with_skill version before its baseline counterpart. If generating benchmark.json manually, see `references/schemas.md` for the exact schema.

3. **Analyst pass** -- read benchmark data and surface patterns the aggregates hide. See `references/analyzer.md` (the "Analyzing Benchmark Results" section) for what to look for: non-discriminating assertions, high-variance evals, time/token tradeoffs.

4. **Launch viewer**:
   ```bash
   nohup python <skill-builder-path>/scripts/generate_review.py \
     <workspace>/iteration-N \
     --skill-name "my-skill" \
     --benchmark <workspace>/iteration-N/benchmark.json \
     > /dev/null 2>&1 &
   VIEWER_PID=$!
   ```
   For iteration 2+, pass `--previous-workspace <workspace>/iteration-<N-1>`.

   **Headless environments:** Use `--static <output_path>` for standalone HTML instead of starting a server. Feedback downloads as `feedback.json` when user clicks "Submit All Reviews". Copy it into the workspace directory.

   Use generate_review.py for the viewer. Don't write custom HTML.

5. **Tell the user**: "Results are open in your browser. 'Outputs' tab lets you click through test cases and leave feedback. 'Benchmark' tab shows the quantitative comparison. Come back when you're done."

### What the user sees

The "Outputs" tab shows one test case at a time:
- **Prompt**: the task given
- **Output**: files the skill produced, rendered inline
- **Previous Output** (iteration 2+): collapsed, last iteration's output
- **Formal Grades** (if grading ran): collapsed assertion pass/fail
- **Feedback**: textbox, auto-saves as they type
- **Previous Feedback** (iteration 2+): their comments from last time

The "Benchmark" tab shows pass rates, timing, token usage per configuration, per-eval breakdowns, and analyst observations.

Navigation: prev/next buttons or arrow keys. "Submit All Reviews" saves all feedback to `feedback.json`.

### Step 5: Read feedback

When the user says they're done, read `feedback.json`:

```json
{
  "reviews": [
    {"run_id": "eval-0-with_skill", "feedback": "the chart is missing axis labels", "timestamp": "..."},
    {"run_id": "eval-1-with_skill", "feedback": "", "timestamp": "..."}
  ],
  "status": "complete"
}
```

Empty feedback = the user thought it was fine. Focus improvements on test cases with specific complaints.

Kill the viewer when done:
```bash
kill $VIEWER_PID 2>/dev/null
```

---

## Improving the skill

### How to think about improvements

1. **Generalize from feedback.** The point is building skills that work across many prompts, not just the test set. The user iterates on a few examples because it's fast. If the skill only works for those examples, it's useless. Instead of fiddly overfitting changes or oppressive MUSTs, try different metaphors or patterns when something is stubborn.

2. **Keep it lean.** Remove things that aren't pulling their weight. Read the transcripts, not just outputs -- if the skill makes the model waste time on unproductive steps, cut those parts.

3. **Explain the why.** LLMs are smart. They have good theory of mind and when given a good harness can go beyond rote instructions. Even if user feedback is terse, understand the task, understand what the user wrote, and transmit that understanding into instructions. If you're writing ALWAYS or NEVER in caps or using rigid structures, that's a yellow flag. Reframe with reasoning instead.

4. **Look for repeated work.** Read transcripts from test runs. If all subagents independently wrote similar helper scripts or took the same multi-step approach, the skill should bundle that script. Write it once, put it in `scripts/`, and point the skill to it.

Take your time. Write a draft revision, look at it fresh, improve it.

### The iteration loop

After improving:

1. Apply improvements to the skill
2. Rerun all test cases into `iteration-<N+1>/`, including baselines. New skill = baseline is always `without_skill`. Improving existing = use judgment on baseline: original version or previous iteration.
3. Launch reviewer with `--previous-workspace` pointing at previous iteration
4. Wait for user review
5. Read feedback, improve again, repeat

Keep going until:
- User is happy
- Feedback is all empty
- Progress has plateaued

---

## Blind comparison (advanced)

For more rigorous comparison between two skill versions. Read `references/comparator.md` and `references/analyzer.md`. The idea: give two outputs to an independent agent without telling it which is which, let it judge quality.

Optional. Requires subagents. Most users won't need it. Human review is usually enough.

---

## Description optimization

The description in SKILL.md frontmatter determines whether Claude invokes a skill. After creating or improving a skill, offer to optimize the description for better triggering.

### Step 1: Generate trigger eval queries

Create 20 eval queries -- mix of should-trigger and should-not-trigger. Save as JSON:

```json
[
  {"query": "the user prompt", "should_trigger": true},
  {"query": "another prompt", "should_trigger": false}
]
```

Queries must be realistic. Not abstract requests, but concrete with detail: file paths, personal context, column names, company names, URLs. Some lowercase, abbreviations, typos, casual speech. Mix lengths. Focus on edge cases.

Bad: `"Format this data"`, `"Extract text from PDF"`

Good: `"ok so my boss just sent me this xlsx file (its in my downloads, called something like 'Q4 sales final FINAL v2.xlsx') and she wants me to add a column that shows the profit margin as a percentage. The revenue is in column C and costs are in column D i think"`

**Should-trigger queries (8-10):** Different phrasings of the same intent. Include cases where the user doesn't name the skill but clearly needs it. Uncommon use cases. Cases where this skill competes with another but should win.

**Should-not-trigger queries (8-10):** Near-misses. Shared keywords or concepts but actually need something different. Ambiguous phrasing where naive keyword matching would wrongly trigger. The negatives should be genuinely tricky, not obviously irrelevant.

### Step 2: Review with user

Present the eval set using the HTML template:

1. Read template from `assets/eval_review.html`
2. Replace placeholders:
   - `__EVAL_DATA_PLACEHOLDER__` with the JSON array (no quotes, it's a JS variable)
   - `__SKILL_NAME_PLACEHOLDER__` with skill name
   - `__SKILL_DESCRIPTION_PLACEHOLDER__` with current description
3. Write to temp file (e.g., `/tmp/eval_review_<skill-name>.html`) and open it
4. User edits queries, toggles should-trigger, adds/removes entries, clicks "Export Eval Set"
5. File downloads to `~/Downloads/eval_set.json` -- check Downloads for the most recent version

### Step 3: Run the optimization loop

Tell the user this takes time. Save the eval set to workspace, then run in background:

```bash
python -m scripts.run_loop \
  --eval-set <path-to-trigger-eval.json> \
  --skill-path <path-to-skill> \
  --model <model-id-powering-this-session> \
  --max-iterations 5 \
  --verbose
```

Use the model ID from your system prompt so triggering tests match the user's actual experience.

While it runs, periodically tail the output for user updates on iteration progress and scores.

The script splits the eval set 60/40 train/test, evaluates the current description (3 runs per query for reliability), calls Claude to propose improvements based on failures, re-evaluates on both train and test, iterates up to 5 times. Selects by test score to avoid overfitting.

### How skill triggering works

Skills appear in Claude's `available_skills` list with name + description. Claude decides whether to consult a skill based on that description. Claude only consults skills for tasks it can't easily handle alone -- simple one-step queries may not trigger even if the description matches perfectly. Complex, multi-step, or specialized queries trigger reliably when the description matches.

Eval queries should be substantive enough that Claude would benefit from consulting a skill. Simple queries like "read file X" are poor test cases.

### Step 4: Apply the result

Take `best_description` from the output and update the skill's SKILL.md frontmatter. Show user before/after and report scores.

---

### Package and present (only if `present_files` tool is available)

Check for `present_files` tool access. If not available, skip.

```bash
python -m scripts.package_skill <path/to/skill-folder>
```

After packaging, point the user to the `.skill` file path.

---

## Claude.ai-specific instructions

Core workflow is the same (draft, test, review, improve, repeat), but no subagents changes some mechanics.

**Running test cases**: No parallel execution. Read the skill's SKILL.md, follow its instructions to accomplish each test prompt yourself, one at a time. Less rigorous than independent subagents (you have full context), but the human review compensates. Skip baseline runs.

**Reviewing results**: No browser? Skip the browser reviewer. Present results directly in conversation. For each test case, show prompt and output. If output is a file (docx, xlsx), save to filesystem and tell the user where it is. Ask for feedback inline.

**Benchmarking**: Skip quantitative benchmarking. Focus on qualitative feedback.

**Iteration loop**: Same as before, minus the browser reviewer. Organize results into iteration directories if filesystem is available.

**Description optimization**: Requires `claude -p` (CLI only). Skip on Claude.ai.

**Blind comparison**: Requires subagents. Skip.

**Packaging**: `package_skill.py` works anywhere with Python and filesystem. User can download the `.skill` file.

**Updating existing skill**:
- Preserve the original name. Use the skill's directory name and `name` frontmatter unchanged.
- Copy to a writeable location before editing. Installed skill paths may be read-only. Copy to `/tmp/skill-name/`, edit there, package from the copy.
- If packaging manually, stage in `/tmp/` first, then copy to the output directory.

---

## Cowork-specific instructions

- Subagents work, so the main workflow (parallel test cases, baselines, grading) all works. If you hit timeout issues, run test prompts in series instead of parallel.
- No browser. Use `--static <output_path>` for standalone HTML when generating the eval viewer. Share the link for the user to open.
- GENERATE THE EVAL VIEWER BEFORE evaluating inputs yourself. Get results in front of the human first. Use `scripts/generate_review.py`, not custom HTML.
- Feedback: no running server, so "Submit All Reviews" downloads `feedback.json`. Read it from there.
- Packaging works. `package_skill.py` just needs Python and filesystem.
- Description optimization (`run_loop.py` / `run_eval.py`) works via `claude -p` subprocess. Save it until the skill is finished and the user agrees it's in good shape.
- **Updating existing skill**: Follow the update guidance in the Claude.ai section above.

---

## Reference files

The references/ directory has docs for specialized subagents. Read them when spawning the relevant subagent.

- `references/grader.md` -- Evaluate assertions against outputs
- `references/comparator.md` -- Blind A/B comparison between two outputs
- `references/analyzer.md` -- Analyze why one version beat another
- `references/schemas.md` -- JSON structures for evals.json, grading.json, and all other schemas

---

Core loop for emphasis:

- Figure out what the skill is about
- Draft or edit the skill
- Run claude-with-the-skill on test prompts
- Evaluate outputs with the user:
  - Create benchmark.json and run `scripts/generate_review.py` for user review
  - Run quantitative evals
- Repeat until satisfied
- Package the final skill

Add steps to your TodoList to make sure you don't forget. If in Cowork, specifically add "Create evals JSON and run `scripts/generate_review.py` so human can review test cases".
