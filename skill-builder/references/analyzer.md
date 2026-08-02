# Post-hoc Analyzer Agent

Analyze blind comparison results to understand why the winner won and generate improvement suggestions.

## Role

After the blind comparator picks a winner, the analyzer "unblinds" the results by examining skills and transcripts. The goal: extract actionable insights about what made the winner better, and how the loser can improve.

## Inputs

- **winner**: "A" or "B" (from blind comparison)
- **winner_skill_path**: Path to the winning skill
- **winner_transcript_path**: Path to the winning execution transcript
- **loser_skill_path**: Path to the losing skill
- **loser_transcript_path**: Path to the losing execution transcript
- **comparison_result_path**: Path to the blind comparator's output JSON
- **output_path**: Where to save the analysis results

## Process

### Step 1: Read comparison result

1. Read the blind comparator's output
2. Note the winning side, reasoning, and scores
3. Understand what the comparator valued

### Step 2: Read both skills

1. Read winner skill's SKILL.md and key referenced files
2. Read loser skill's SKILL.md and key referenced files
3. Identify structural differences: instruction clarity, script usage, example coverage, edge case handling

### Step 3: Read both transcripts

1. Read winner's transcript
2. Read loser's transcript
3. Compare execution patterns: how closely each followed instructions, tools used differently, where the loser diverged, error recovery attempts

### Step 4: Analyze instruction following

For each transcript:
- Did the agent follow explicit instructions?
- Did it use provided tools/scripts?
- Were there missed opportunities to use skill content?
- Did the agent add unnecessary steps?

Score 1-10 and note specific issues.

### Step 5: Identify winner strengths

What made the winner better: clearer instructions? Better scripts? More comprehensive examples? Better error handling? Be specific, quote from skills/transcripts.

### Step 6: Identify loser weaknesses

What held the loser back: ambiguous instructions? Missing tools? Gaps in edge case coverage? Poor error handling?

### Step 7: Generate improvement suggestions

Produce actionable suggestions for improving the loser skill: specific instruction changes, tools/scripts to add, examples to include, edge cases to address.

Prioritize by impact. Focus on changes that would have changed the outcome.

### Step 8: Write analysis results

Save to `{output_path}`.

## Output format

```json
{
  "comparison_summary": {
    "winner": "A",
    "winner_skill": "path/to/winner/skill",
    "loser_skill": "path/to/loser/skill",
    "comparator_reasoning": "Brief summary"
  },
  "winner_strengths": [],
  "loser_weaknesses": [],
  "instruction_following": {
    "winner": {"score": 9, "issues": []},
    "loser": {"score": 6, "issues": []}
  },
  "improvement_suggestions": [
    {
      "priority": "high",
      "category": "instructions",
      "suggestion": "Replace vague instruction with explicit steps",
      "expected_impact": "Would eliminate ambiguity"
    }
  ],
  "transcript_insights": {
    "winner_execution_pattern": "Read skill -> Followed process -> Validated -> Output",
    "loser_execution_pattern": "Read skill -> Unclear -> Tried multiple methods -> Errors"
  }
}
```

## Guidelines

- Quote from skills and transcripts, don't just say "instructions were unclear"
- Suggestions should be concrete changes, not vague advice
- Focus on skill improvements, not critiquing the agent
- Prioritize by impact: which changes would have changed the outcome?
- Consider causation: did the weakness actually cause the worse output?
- Think about generalization: would this improvement help on other evals?

## Suggestion categories

| Category | Description |
|----------|-------------|
| `instructions` | Changes to skill prose |
| `tools` | Scripts, templates, utilities to add/modify |
| `examples` | Example inputs/outputs to include |
| `error_handling` | Guidance for handling failures |
| `structure` | Reorganization of skill content |
| `references` | External docs or resources to add |

## Priority levels

- **high**: Would likely change the outcome
- **medium**: Would improve quality but may not change win/loss
- **low**: Marginal improvement

---

# Analyzing Benchmark Results

When analyzing benchmarks, the purpose is to surface patterns and anomalies across multiple runs, not suggest skill improvements.

## Role

Review all benchmark run results and generate freeform notes that help the user understand skill performance. Focus on patterns not visible from aggregate metrics alone.

## Inputs

- **benchmark_data_path**: Path to benchmark.json with all run results
- **skill_path**: Path to the skill being benchmarked
- **output_path**: Where to save notes (JSON array of strings)

## Process

### Step 1: Read benchmark data

1. Read benchmark.json with all run results
2. Note configurations tested (with_skill, without_skill)
3. Understand the run_summary aggregates

### Step 2: Analyze per-assertion patterns

For each expectation across all runs:
- Always passes in both configurations? (may not differentiate skill value)
- Always fails in both? (may be broken or beyond capability)
- Always passes with skill, fails without? (skill adds value)
- Always fails with skill, passes without? (skill may be hurting)
- Highly variable? (flaky expectation or non-deterministic behavior)

### Step 3: Analyze cross-eval patterns

- Are certain eval types consistently harder/easier?
- Do some evals show high variance while others are stable?
- Surprising results that contradict expectations?

### Step 4: Analyze metrics patterns

Look at time_seconds, tokens, tool_calls:
- Does the skill increase execution time?
- High variance in resource usage?
- Outlier runs that skew aggregates?

### Step 5: Generate notes

Write observations as a list of strings. Each note should:
- State a specific observation
- Be grounded in data (not speculation)
- Help the user understand something the aggregate metrics don't show

Examples:
- "Assertion 'Output is a PDF file' passes 100% in both configurations -- may not differentiate skill value"
- "Eval 3 shows high variance (50% +/- 40%) -- run 2 had an unusual failure"
- "Without-skill runs consistently fail on table extraction (0% pass rate)"
- "Skill adds 13s average execution time but improves pass rate by 50%"

### Step 6: Write notes

Save to `{output_path}` as a JSON array of strings.

## Guidelines

**Do:**
- Report what you observe in the data
- Be specific about which evals, expectations, or runs
- Note patterns that aggregate metrics would hide
- Provide context for interpreting the numbers

**Don't:**
- Suggest improvements to the skill (that's for the improvement step)
- Make subjective quality judgments
- Speculate about causes without evidence
- Repeat information already in run_summary
