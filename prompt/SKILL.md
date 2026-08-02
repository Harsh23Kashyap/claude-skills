---
name: prompt
version: 3.0.0
description: Use this skill when writing commands, hooks, skills for Claude Code agents, or prompts for sub-agents or any other LLM interaction. Also use for optimizing prompts, improving LLM outputs, or designing production prompt templates.
allowed-tools:
  - Read
  - Write
  - Edit
  - Grep
  - Glob
  - Bash
  - AskUserQuestion
  - Agent
---

# Prompt Engineering (v3)

Create, optimize, test, and route prompts for any LLM interaction.

## Usage

```
/prompt                              # auto-detects context, asks if unclear
/prompt --create "code review bot"   # create a new prompt with CoT reasoning
/prompt --optimize                   # paste an existing prompt to improve
/prompt --review                     # audit a prompt for weaknesses
/prompt --template code-review       # get a ready-to-use template
/prompt --test                       # dry-run simulation with sample inputs
/prompt --doc                        # write structured markdown doc to disk
/prompt --save <path>                # write raw prompt text to a file
/prompt help                         # show modes and templates
```

## Help Handler

If the user's input is `help` or `/prompt help`, print this and stop:

```
/prompt — Prompt Engineering Skill (v3)

Create, optimize, test, and route prompts for any LLM interaction.

MODES
  --create <desc>     Build a new prompt step-by-step with chain-of-thought
  --optimize          Improve an existing prompt (paste it in)
  --review            Audit a prompt for weaknesses and escape routes
  --template <name>   Get a ready-to-use template
  --test              Dry-run simulation: test a prompt with sample inputs

FLAGS
  --doc               Write structured markdown doc to disk
  --save <path>       Write raw prompt text to a file

CONTEXT DETECTION (automatic)
  Infers target format from environment:
  SKILL.md open → skill mode | agent .md → agent mode
  settings.json/hooks → hook mode | anthropic SDK → API mode
  subagent spawning → subagent mode

HANDOFF ROUTING (after generation)
  skill body → /skill-builder | agent def → agent-builder
  hook → /update-config | API → /claude-api
  finite-loop → loop-prompt-enhancer

TEMPLATES
  code-review         Review code for bugs, style, performance
  bug-fix             Diagnose and fix a bug from description
  feature-spec        Write a feature specification from requirements
  test-gen            Generate tests for a function/module
  summarize           Summarize content with constraints
  agent-prompt        Prompt for a Claude Code subagent
  skill-prompt        SKILL.md structure for a new skill

THEORY (reference sections below)
  Few-shot, chain-of-thought, system prompt design, progressive disclosure,
  persuasion principles, agent prompting best practices
```

---

## Mode Detection

If no flag, use `AskUserQuestion`:
```
header: "Mode"
question: "What do you need?"
options:
  - Create a new prompt — build from scratch with chain-of-thought
  - Optimize an existing prompt — improve what you have
  - Review/audit a prompt — find weaknesses and escape routes
  - Get a template — ready-to-use prompt for common tasks
```

---

## Create Mode (--create)

Build a prompt step-by-step using chain-of-thought reasoning. The output is a production-ready prompt.

### Process

**Step 1: Understand the task**

Ask with `AskUserQuestion`:
```
header: "Task type"
question: "What kind of prompt are you building?"
options:
  - Claude Code skill/command — SKILL.md or command definition
  - Subagent prompt — prompt for a spawned agent
  - API prompt — system/user prompt for Claude API
  - Generic — any other LLM interaction
```

**Step 2: Chain-of-thought decomposition**

Think through these questions out loud before writing anything:

1. **What is the input?** What will the LLM receive? (user text, code, data, images)
2. **What is the desired output?** Be specific: format, length, structure, tone.
3. **What are the failure modes?** How could the LLM get this wrong?
4. **What examples exist?** Can we show 2-3 input-output pairs?
5. **What constraints matter?** Token budget, latency, safety, accuracy.
6. **What escape routes must be blocked?** (LLM saying "I can't", deferring, hallucinating)

Present this reasoning to the user before writing the prompt.

**Step 3: Draft the prompt**

Structure:
```
[Role/Context] — who is the LLM in this scenario
[Task] — what to do, in imperative language
[Constraints] — what NOT to do, boundaries
[Examples] — 2-3 input-output pairs if applicable
[Output format] — exact structure expected
[Error handling] — what to do when uncertain
```

**Step 4: Self-audit**

Before presenting, check:
- Does every instruction earn its tokens? Remove filler.
- Are there ambiguous instructions? Tighten them.
- What would an LLM misinterpret? Add clarification.
- Are escape routes blocked? ("If you can't find X, do Y" not "If you can't find X, say so")
- Is the output format unambiguous?

**Step 5: Present and iterate**

Show the prompt. Ask:
```
header: "Review"
question: "How does this prompt look?"
options:
  - Looks good, save it — write to a file
  - Needs tweaks — I'll point out what to change
  - Too long — compress it
  - Too short — add more detail
```

---

## Optimize Mode (--optimize)

User pastes an existing prompt. Improve it.

### Optimization Checklist

| Check | What to Look For | Action |
|-------|-----------------|--------|
| **Token waste** | Redundant explanations, filler phrases, obvious instructions | Delete or compress |
| **Ambiguity** | Instructions with multiple interpretations | Tighten with specifics |
| **Missing examples** | No input-output pairs | Add 2-3 few-shot examples |
| **Weak output format** | "Return a response" (vague) | Specify exact format (JSON, markdown, bullet list) |
| **No error handling** | What if input is empty? Malformed? Out of scope? | Add fallback instructions |
| **Escape routes open** | LLM can say "I can't" or "I don't have enough info" | Block with specific fallback actions |
| **Context waste** | Explaining things the LLM already knows | Remove assumed knowledge |
| **Instruction order** | Important rules buried at the bottom | Move critical rules to top (primacy effect) |
| **Missing constraints** | No length limit, no format, no tone guidance | Add explicit constraints |

### Output

Present the optimized version with a diff summary:
```
Changes:
- Removed 45 tokens of filler (token waste)
- Added 2 few-shot examples
- Tightened output format from "response" to JSON schema
- Blocked escape route: added fallback for missing data
- Moved safety constraints to top

Before: ~320 tokens
After: ~280 tokens (-12%, more reliable)
```

---

## Review Mode (--review)

Audit a prompt without rewriting it. Score it on 5 dimensions:

| Dimension | Score 1-5 | What It Measures |
|-----------|-----------|-----------------|
| **Clarity** | 1=ambiguous, 5=unambiguous | Can the LLM misinterpret any instruction? |
| **Efficiency** | 1=bloated, 5=minimal | Every token earns its place? |
| **Robustness** | 1=fragile, 5=bulletproof | Handles edge cases, bad input, uncertainty? |
| **Escape coverage** | 1=wide open, 5=locked down | LLM can't weasel out of the task? |
| **Output quality** | 1=vague, 5=precise | Output format is unambiguous? |

Present scores with specific findings and fix suggestions.

---

## Ready-to-Use Templates

### code-review

```markdown
Review this {language} code for correctness, performance, and style.

Focus areas:
1. Logic errors and edge cases
2. Performance bottlenecks
3. Security vulnerabilities (OWASP top 10)
4. Code style and readability

For each issue found, provide:
- **Line:** approximate location
- **Severity:** critical / important / minor
- **Issue:** what's wrong
- **Fix:** how to fix it

If no issues found in a category, skip it. Don't pad with praise.

Code:
{code}
```

### bug-fix

```markdown
Diagnose and fix this bug.

**Symptom:** {description}
**Expected:** {expected_behavior}
**Actual:** {actual_behavior}
**Reproduce:** {steps}

Think step by step:
1. What could cause this symptom?
2. Which component is most likely responsible?
3. What's the minimal fix?

Provide:
- Root cause (1-2 sentences)
- Fix (code diff)
- Test to verify the fix works
```

### test-gen

```markdown
Generate tests for this function/module.

Code to test:
{code}

Requirements:
- Cover: happy path, edge cases, error cases
- Framework: {jest | pytest | go test | etc}
- Style: arrange-act-assert
- No mocks unless the dependency is external (DB, API, filesystem)

For each test:
- Name: describe the scenario being tested
- Input: specific values, not random
- Expected: exact output or behavior
```

### agent-prompt

```markdown
You are a {role} agent. Your task is {task}.

Context:
{background_info}

Instructions:
1. {step_1}
2. {step_2}
3. {step_3}

Constraints:
- {constraint_1}
- {constraint_2}

Output format:
{format}

If you cannot complete the task, explain specifically what's blocking you
and what information you need. Do NOT say "I can't do this" without
explaining why and suggesting an alternative approach.
```

### summarize

```markdown
Summarize this content in {format: bullet points | paragraph | table}.

Constraints:
- Maximum {N} {words | sentences | bullet points}
- Focus on: {key topics}
- Audience: {technical | executive | general}
- Preserve: specific numbers, dates, names

Content:
{content}
```

---

## Prompt Engineering Patterns

## Core Capabilities

### 1. Few-Shot Learning

Teach the model by showing examples instead of explaining rules. Include 2-5 input-output pairs that demonstrate the desired behavior. Use when you need consistent formatting, specific reasoning patterns, or handling of edge cases. More examples improve accuracy but consume tokens—balance based on task complexity.

**Example:**

```markdown
Extract key information from support tickets:

Input: "My login doesn't work and I keep getting error 403"
Output: {"issue": "authentication", "error_code": "403", "priority": "high"}

Input: "Feature request: add dark mode to settings"
Output: {"issue": "feature_request", "error_code": null, "priority": "low"}

Now process: "Can't upload files larger than 10MB, getting timeout"
```

### 2. Chain-of-Thought Prompting

Request step-by-step reasoning before the final answer. Add "Let's think step by step" (zero-shot) or include example reasoning traces (few-shot). Use for complex problems requiring multi-step logic, mathematical reasoning, or when you need to verify the model's thought process. Improves accuracy on analytical tasks by 30-50%.

**Example:**

```markdown
Analyze this bug report and determine root cause.

Think step by step:
1. What is the expected behavior?
2. What is the actual behavior?
3. What changed recently that could cause this?
4. What components are involved?
5. What is the most likely root cause?

Bug: "Users can't save drafts after the cache update deployed yesterday"
```

### 3. Prompt Optimization

Systematically improve prompts through testing and refinement. Start simple, measure performance (accuracy, consistency, token usage), then iterate. Test on diverse inputs including edge cases. Use A/B testing to compare variations. Critical for production prompts where consistency and cost matter.

**Example:**

```markdown
Version 1 (Simple): "Summarize this article"
→ Result: Inconsistent length, misses key points

Version 2 (Add constraints): "Summarize in 3 bullet points"
→ Result: Better structure, but still misses nuance

Version 3 (Add reasoning): "Identify the 3 main findings, then summarize each"
→ Result: Consistent, accurate, captures key information
```

### 4. Template Systems

Build reusable prompt structures with variables, conditional sections, and modular components. Use for multi-turn conversations, role-based interactions, or when the same pattern applies to different inputs. Reduces duplication and ensures consistency across similar tasks.

**Example:**

```python
# Reusable code review template
template = """
Review this {language} code for {focus_area}.

Code:
{code_block}

Provide feedback on:
{checklist}
"""

# Usage
prompt = template.format(
    language="Python",
    focus_area="security vulnerabilities",
    code_block=user_code,
    checklist="1. SQL injection\n2. XSS risks\n3. Authentication"
)
```

### 5. System Prompt Design

Set global behavior and constraints that persist across the conversation. Define the model's role, expertise level, output format, and safety guidelines. Use system prompts for stable instructions that shouldn't change turn-to-turn, freeing up user message tokens for variable content.

**Example:**

```markdown
System: You are a senior backend engineer specializing in API design.

Rules:
- Always consider scalability and performance
- Suggest RESTful patterns by default
- Flag security concerns immediately
- Provide code examples in Python
- Use early return pattern

Format responses as:
1. Analysis
2. Recommendation
3. Code example
4. Trade-offs
```

## Key Patterns

### Progressive Disclosure

Start with simple prompts, add complexity only when needed:

1. **Level 1**: Direct instruction
   - "Summarize this article"

2. **Level 2**: Add constraints
   - "Summarize this article in 3 bullet points, focusing on key findings"

3. **Level 3**: Add reasoning
   - "Read this article, identify the main findings, then summarize in 3 bullet points"

4. **Level 4**: Add examples
   - Include 2-3 example summaries with input-output pairs

### Instruction Hierarchy

```
[System Context] → [Task Instruction] → [Examples] → [Input Data] → [Output Format]
```

### Error Recovery

Build prompts that gracefully handle failures:

- Include fallback instructions
- Request confidence scores
- Ask for alternative interpretations when uncertain
- Specify how to indicate missing information

## Best Practices

1. **Be Specific**: Vague prompts produce inconsistent results
2. **Show, Don't Tell**: Examples are more effective than descriptions
3. **Test Extensively**: Evaluate on diverse, representative inputs
4. **Iterate Rapidly**: Small changes can have large impacts
5. **Monitor Performance**: Track metrics in production
6. **Version Control**: Treat prompts as code with proper versioning
7. **Document Intent**: Explain why prompts are structured as they are

## Common Pitfalls

- **Over-engineering**: Starting with complex prompts before trying simple ones
- **Example pollution**: Using examples that don't match the target task
- **Context overflow**: Exceeding token limits with excessive examples
- **Ambiguous instructions**: Leaving room for multiple interpretations
- **Ignoring edge cases**: Not testing on unusual or boundary inputs

## Integration Patterns

### With RAG Systems

```python
# Combine retrieved context with prompt engineering
prompt = f"""Given the following context:
{retrieved_context}

{few_shot_examples}

Question: {user_question}

Provide a detailed answer based solely on the context above. If the context doesn't contain enough information, explicitly state what's missing."""
```

### With Validation

```python
# Add self-verification step
prompt = f"""{main_task_prompt}

After generating your response, verify it meets these criteria:
1. Answers the question directly
2. Uses only information from provided context
3. Cites specific sources
4. Acknowledges any uncertainty

If verification fails, revise your response."""
```

## Performance Optimization

### Token Efficiency

- Remove redundant words and phrases
- Use abbreviations consistently after first definition
- Consolidate similar instructions
- Move stable content to system prompts

### Latency Reduction

- Minimize prompt length without sacrificing quality
- Use streaming for long-form outputs
- Cache common prompt prefixes
- Batch similar requests when possible

---

# Agent Prompting Best Practices

Based on Anthropic's official best practices for agent prompting.

## Core principles

### Context Window

The "context window" refers to the entirety of the amount of text a language model can look back on and reference when generating new text plus the new text it generates. This is different from the large corpus of data the language model was trained on, and instead represents a "working memory" for the model. A larger context window allows the model to understand and respond to more complex and lengthy prompts, while a smaller context window may limit the model's ability to handle longer prompts or maintain coherence over extended conversations.

- Progressive token accumulation: As the conversation advances through turns, each user message and assistant response accumulates within the context window. Previous turns are preserved completely.
- Linear growth pattern: The context usage grows linearly with each turn, with previous turns preserved completely.
- 200K token capacity: The total available context window (200,000 tokens) represents the maximum capacity for storing conversation history and generating new output from Claude.
- Input-output flow: Each turn consists of:
  - Input phase: Contains all previous conversation history plus the current user message
  - Output phase: Generates a text response that becomes part of a future input

### Concise is key

The context window is a public good. Your prompt, command, skill shares the context window with everything else Claude needs to know, including:

- The system prompt
- Conversation history
- Other commands, skills, hooks, metadata
- Your actual request

**Default assumption**: Claude is already very smart

Only add context Claude doesn't already have. Challenge each piece of information:

- "Does Claude really need this explanation?"
- "Can I assume Claude knows this?"
- "Does this paragraph justify its token cost?"

**Good example: Concise** (approximately 50 tokens):

````markdown
## Extract PDF text

Use pdfplumber for text extraction:

```python
import pdfplumber

with pdfplumber.open("file.pdf") as pdf:
    text = pdf.pages[0].extract_text()
```
````

**Bad example: Too verbose** (approximately 150 tokens):

```markdown
## Extract PDF text

PDF (Portable Document Format) files are a common file format that contains
text, images, and other content. To extract text from a PDF, you'll need to
use a library. There are many libraries available for PDF processing, but we
recommend pdfplumber because it's easy to use and handles most cases well.
First, you'll need to install it using pip. Then you can use the code below...
```

The concise version assumes Claude knows what PDFs are and how libraries work.

### Set appropriate degrees of freedom

Match the level of specificity to the task's fragility and variability.

**High freedom** (text-based instructions):

Use when:

- Multiple approaches are valid
- Decisions depend on context
- Heuristics guide the approach

Example:

```markdown
## Code review process

1. Analyze the code structure and organization
2. Check for potential bugs or edge cases
3. Suggest improvements for readability and maintainability
4. Verify adherence to project conventions
```

**Medium freedom** (pseudocode or scripts with parameters):

Use when:

- A preferred pattern exists
- Some variation is acceptable
- Configuration affects behavior

Example:

````markdown
## Generate report

Use this template and customize as needed:

```python
def generate_report(data, format="markdown", include_charts=True):
    # Process data
    # Generate output in specified format
    # Optionally include visualizations
```
````

**Low freedom** (specific scripts, few or no parameters):

Use when:

- Operations are fragile and error-prone
- Consistency is critical
- A specific sequence must be followed

Example:

````markdown
## Database migration

Run exactly this script:

```bash
python scripts/migrate.py --verify --backup
```

Do not modify the command or add additional flags.
````

**Analogy**: Think of Claude as a robot exploring a path:

- **Narrow bridge with cliffs on both sides**: There's only one safe way forward. Provide specific guardrails and exact instructions (low freedom). Example: database migrations that must run in exact sequence.
- **Open field with no hazards**: Many paths lead to success. Give general direction and trust Claude to find the best route (high freedom). Example: code reviews where context determines the best approach.

---

# Persuasion Principles for Agent Communication

Useful for writing prompts, including but not limited to: commands, hooks, skills for Claude Code, or prompts for sub agents or any other LLM interaction.

## Overview

LLMs respond to the same persuasion principles as humans. Understanding this psychology helps you design more effective skills - not to manipulate, but to ensure critical practices are followed even under pressure.

**Research foundation:** Meincke et al. (2025) tested 7 persuasion principles with N=28,000 AI conversations. Persuasion techniques more than doubled compliance rates (33% → 72%, p < .001).

## The Seven Principles

### 1. Authority

**What it is:** Deference to expertise, credentials, or official sources.

**How it works in prompts:**

- Imperative language: "YOU MUST", "Never", "Always"
- Non-negotiable framing: "No exceptions"
- Eliminates decision fatigue and rationalization

**When to use:**

- Discipline-enforcing skills (TDD, verification requirements)
- Safety-critical practices
- Established best practices

**Example:**

```markdown
✅ Write code before test? Delete it. Start over. No exceptions.
❌ Consider writing tests first when feasible.
```

### 2. Commitment

**What it is:** Consistency with prior actions, statements, or public declarations.

**How it works in prompts:**

- Require announcements: "Announce skill usage"
- Force explicit choices: "Choose A, B, or C"
- Use tracking: TodoWrite for checklists

**When to use:**

- Ensuring skills are actually followed
- Multi-step processes
- Accountability mechanisms

**Example:**

```markdown
✅ When you find a skill, you MUST announce: "I'm using [Skill Name]"
❌ Consider letting your partner know which skill you're using.
```

### 3. Scarcity

**What it is:** Urgency from time limits or limited availability.

**How it works in prompts:**

- Time-bound requirements: "Before proceeding"
- Sequential dependencies: "Immediately after X"
- Prevents procrastination

**When to use:**

- Immediate verification requirements
- Time-sensitive workflows
- Preventing "I'll do it later"

**Example:**

```markdown
✅ After completing a task, IMMEDIATELY request code review before proceeding.
❌ You can review code when convenient.
```

### 4. Social Proof

**What it is:** Conformity to what others do or what's considered normal.

**How it works in prompts:**

- Universal patterns: "Every time", "Always"
- Failure modes: "X without Y = failure"
- Establishes norms

**When to use:**

- Documenting universal practices
- Warning about common failures
- Reinforcing standards

**Example:**

```markdown
✅ Checklists without TodoWrite tracking = steps get skipped. Every time.
❌ Some people find TodoWrite helpful for checklists.
```

### 5. Unity

**What it is:** Shared identity, "we-ness", in-group belonging.

**How it works in prompts:**

- Collaborative language: "our codebase", "we're colleagues"
- Shared goals: "we both want quality"

**When to use:**

- Collaborative workflows
- Establishing team culture
- Non-hierarchical practices

**Example:**

```markdown
✅ We're colleagues working together. I need your honest technical judgment.
❌ You should probably tell me if I'm wrong.
```

### 6. Reciprocity

**What it is:** Obligation to return benefits received.

**When to avoid:** Almost always — other principles more effective, can feel manipulative.

### 7. Liking

**What it is:** Preference for cooperating with those we like.

**When to avoid:** Always for discipline enforcement — conflicts with honest feedback culture and creates sycophancy.

## Principle Combinations by Prompt Type

| Prompt Type | Use | Avoid |
|------------|-----|-------|
| Discipline-enforcing | Authority + Commitment + Social Proof | Liking, Reciprocity |
| Guidance/technique | Moderate Authority + Unity | Heavy authority |
| Collaborative | Unity + Commitment | Authority, Liking |
| Reference | Clarity only | All persuasion |

## Why This Works: The Psychology

**Bright-line rules reduce rationalization:**

- "YOU MUST" removes decision fatigue
- Absolute language eliminates "is this an exception?" questions
- Explicit anti-rationalization counters close specific loopholes

**Implementation intentions create automatic behavior:**

- Clear triggers + required actions = automatic execution
- "When X, do Y" more effective than "generally do Y"
- Reduces cognitive load on compliance

**LLMs are parahuman:**

- Trained on human text containing these patterns
- Authority language precedes compliance in training data
- Commitment sequences (statement → action) frequently modeled
- Social proof patterns (everyone does X) establish norms

## Ethical Use

**Legitimate:**

- Ensuring critical practices are followed
- Creating effective documentation
- Preventing predictable failures

**Illegitimate:**

- Manipulating for personal gain
- Creating false urgency
- Guilt-based compliance

**The test:** Would this technique serve the user's genuine interests if they fully understood it?

## Quick Reference

When designing a prompt, ask:

1. **What type is it?** (Discipline vs. guidance vs. reference)
2. **What behavior am I trying to change?**
3. **Which principle(s) apply?** (Usually authority + commitment for discipline)
4. **Am I combining too many?** (Don't use all seven)
5. **Is this ethical?** (Serves user's genuine interests?)

---

# v3 Features

## Smart Context Detection

Before asking "what type of prompt?", introspect the environment to auto-detect.

### Detection Rules (first match wins)

1. **Skill prompt** — SKILL.md open, path contains `skills/`, mentions "skill", frontmatter with `name:`/`description:`
   - → Enter skill prompt mode. At end, offer: "Hand off to /skill-builder to finalize?"

2. **Agent prompt** — Agent .md in context, file in `agents/` dir, YAML with `model:`/`tools:`, mentions "agent"/"subagent"
   - → Enter agent prompt mode. At end, offer: "Hand off to agent-builder to create the file?"

3. **Hook prompt** — Mentions "hook", "settings.json", "when X happens", "before/after", automated behavior
   - → Enter hook prompt mode. At end, offer: "Hand off to /update-config to wire it up?"

4. **API prompt** — Code importing `anthropic`/`@anthropic-ai/sdk` in context, mentions "system prompt", "API"
   - → Enter API prompt mode. At end, offer: "Hand off to /claude-api to integrate?"

5. **Subagent prompt** — Agent tool usage in conversation, mentions "spawn", "delegate", spawning subagents
   - → Enter subagent prompt mode.

6. **Finite-loop prompt** — Mentions "loop", "iterate", "finite-loop", recurring task
   - → Offer: "Hand off to finite-loop:loop-prompt-enhancer?"

7. **No match** — Use `AskUserQuestion` fallback:
   ```
   header: "Target"
   question: "What kind of prompt are you building?"
   options:
     - Claude Code skill — SKILL.md for a slash command
     - Subagent/agent — prompt for a spawned agent or agent definition
     - API system prompt — for Claude API calls
     - Generic — any other LLM interaction
   ```

### Skill/Agent Awareness

The skill has awareness of all available skills and agents in the environment. When generating a prompt, cross-reference against known skills/agents to:
- Avoid duplicating existing functionality
- Suggest integration points ("this could call /3gpp for spec lookups")
- Recommend appropriate tools for the allowed-tools list

---

## Dry-Run Simulation (--test)

Test a prompt by role-playing as the prompted agent with sample inputs.

### Process

1. **Identify the prompt to test:**
   - If just generated in this session, use that prompt
   - If `--test` invoked standalone, ask user to paste or point to a prompt file

2. **Get test input:**
   Use `AskUserQuestion`:
   ```
   header: "Test input"
   question: "What input should I test this prompt with?"
   options:
     - I'll paste an input — let me provide something
     - Generate a typical input — create a realistic test case
     - Generate an edge case — create a tricky/adversarial input
   ```

3. **Simulate the response:**
   - Role-play AS the prompted agent
   - Follow the prompt's instructions exactly as written
   - Show output in a fenced block:
   ```
   --- Simulated Output ---
   [the response the agent would produce]
   --- End Simulation ---
   ```

4. **Evaluate:**
   Use `AskUserQuestion`:
   ```
   header: "Result"
   question: "How did the prompt perform?"
   options:
     - Good, try another input — test with different data
     - Output was wrong — I'll explain what to fix
     - Auto-suggest improvements — apply optimization based on what failed
     - Done testing — finalize the prompt
   ```

5. **If "auto-suggest":** Run the Optimization Checklist (from Optimize Mode) specifically targeting what went wrong in the simulation. Present the improved version and re-test.

### Loop until done

Repeat steps 2-4 until user says "done testing" or "ship it."

---

## Handoff Router

After generating, optimizing, or testing a prompt, offer routing to the appropriate downstream skill.

### Routing Table

| Prompt characteristics | Route to | What happens |
|---|---|---|
| Has SKILL.md structure (frontmatter, trigger rules, allowed-tools) | `/skill-builder` | Wraps into proper skill directory |
| Has agent YAML frontmatter (model, tools, color) | `agent-builder:agent-builder` | Creates agent .md file |
| Describes automated behavior ("when X", "before Y") | `/update-config` | Wires into settings.json as hook |
| Is a system prompt for Claude API calls | `/claude-api` | Integrates into API code |
| Is a finite-loop task prompt | `finite-loop:loop-prompt-enhancer` | Optimizes for iterative execution |
| Is a subagent prompt for Agent tool calls | (stays here) | Output for copy-paste into Agent prompt field |

### Presentation

After the prompt is finalized:
```
header: "Route"
question: "This looks like a [detected type]. Want me to hand off?"
options:
  - Yes, hand off to [skill] — route for finalization
  - No, just output here — keep in conversation
  - Save to file — write with --doc or --save
```

If user says "Yes", invoke the target skill with the generated prompt as context.

---

## Output Rules

**Default:** Output prompt in conversation only. Never write to disk unless asked.

**`--doc` flag:** Write a structured markdown document:
```markdown
# [Prompt Name]

## Purpose
[One-line description]

## Prompt
\`\`\`
[The actual prompt text]
\`\`\`

## Usage
[What inputs it expects, what it produces]

## Examples
[2-3 input-output examples]

## Notes
[Design decisions, known limitations]
```

Save location: ask user or default to `./prompts/[name].md`.

**`--save <path>` flag:** Write just the raw prompt text to the specified path. No wrapper.
