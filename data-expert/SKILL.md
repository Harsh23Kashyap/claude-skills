---
name: data-expert
description: >
  Unified data analytics router for this domain. Use this when the user asks for
  any analytics work and does not know which specialist to pick, or when the task
  spans multiple areas like SQL + dashboards + modeling + MLOps. This skill
  automatically routes to one or more of: data-analyst, data-scientist,
  business-intelligence, analytics-engineer, ml-ops-engineer.
license: MIT + Commons Clause
metadata:
  version: 1.0.0
  author: borghei
  category: data-analytics
  updated: 2026-06-13
  tags: [analytics-router, orchestration, data-analytics, multi-skill]
---

# Data Expert

Use one command for the whole analytics stack. This skill decides which specialist skill to use and when to combine them.

## Usage

```bash
/data-expert                                  # auto-route by intent
/data-expert route "build retention dashboard"  # show routing decision first
/data-expert plan "reduce churn with ML"        # multi-skill execution plan
/data-expert map                               # show all available specialists
/data-expert help                              # show help
```

## Help Handler

If input is `help`, print this and stop:

```text
/data-expert — Unified Data Analytics Router

MODES
  default / route <task>   Detect required specialist skill(s)
  plan <task>              Build an execution plan across multiple skills
  map                      Show specialist skill map and handoff rules
  help                     This help text

SPECIALIST SKILLS
  data-analyst             SQL, ad-hoc analysis, reporting
  data-scientist           modeling, experiments, feature engineering
  business-intelligence    KPI systems, dashboards, executive reporting
  analytics-engineer       dbt models, warehouse transformations, data tests
  ml-ops-engineer          deployment, monitoring, drift, model registry
```

## Skill Map

| Specialist | Primary Use |
|------------|-------------|
| `data-analyst` | SQL analysis, cohorts, funnels, business insights |
| `data-scientist` | predictive modeling, experimentation, statistical inference |
| `business-intelligence` | dashboard strategy, KPI definitions, stakeholder reporting |
| `analytics-engineer` | dbt layers, dimensional modeling, semantic layer quality |
| `ml-ops-engineer` | model serving, observability, drift detection, promotion workflows |

## Routing Rules

When a request arrives, classify it using these rules:

1. Route to exactly one specialist if one domain is clearly dominant.
2. Route to multiple specialists if the task crosses stages.
3. Prefer this flow for end-to-end work:
   - `analytics-engineer` -> `data-analyst` -> `business-intelligence`
   - Add `data-scientist` when prediction/causality is needed.
   - Add `ml-ops-engineer` when moving models to production.
4. If user asks vaguely (for example, "help with analytics"), ask for objective, data source, and deliverable first.

## Combination Patterns

### Pattern A: Reporting pipeline
- Use `analytics-engineer` for model quality and reliable marts.
- Use `data-analyst` for analysis and metric validation.
- Use `business-intelligence` for dashboard build and KPI communication.

### Pattern B: Experiment-to-production ML
- Use `data-scientist` for hypothesis, model, and evaluation.
- Use `ml-ops-engineer` for registry, deployment, and monitoring.
- Use `business-intelligence` for KPI tracking and stakeholder visibility.

### Pattern C: Data quality rescue
- Use `analytics-engineer` for schema/tests/freshness.
- Use `data-analyst` to quantify business impact.
- Use `business-intelligence` to surface health KPIs in recurring reports.

## Interaction Rules

1. Use `AskUserQuestion` for menu-based clarification.
2. If the request is ambiguous, ask one focused routing question before execution.
3. Show routing rationale in one short block:
   - Task type
   - Chosen skill(s)
   - Why each skill is included
4. If multiple skills are selected, produce a phased plan with handoff outputs between phases.

## Output Format

Always respond in this structure:

```markdown
## Routing Decision
- **Task:** <user task>
- **Selected skills:** <one or more>
- **Why:** <short rationale>

## Execution Plan
1. <phase 1 with owner skill>
2. <phase 2 with owner skill>
3. <phase 3 with owner skill>

## Handoffs
- Output from phase N -> input to phase N+1

## Deliverables
- <files, dashboards, reports, models, or validation outputs>
```

## Guardrails

- Do not force all five specialists when one is enough.
- Do not skip specialist routing for multi-domain tasks.
- Do not invent data sources or metrics.
- Keep recommendations implementable with the scripts and references in this domain.

## File References

- `analytics-engineer/SKILL.md`
- `business-intelligence/SKILL.md`
- `data-analyst/SKILL.md`
- `data-scientist/SKILL.md`
- `ml-ops-engineer/SKILL.md`

Read only the needed specialist files for the current request. For cross-domain tasks, read all relevant specialist files before finalizing the plan.


<!-- BEGIN OFFICE ADDITIONS office:/Users/harshkashyap/Downloads/skills @ 2026-08-13 (SKILL.md) -->
description: Routes analytics work to data analysis, data science, business intelligence, analytics engineering, or MLOps guidance. Use for cross-domain data work or when the appropriate specialty is unclear.
1. Ask one concise normal chat question for menu-style clarification.
<!-- END OFFICE ADDITIONS -->
