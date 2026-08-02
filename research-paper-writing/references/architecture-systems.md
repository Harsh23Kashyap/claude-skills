# Architecture & Multi-Agent Systems

**Goal:** Explain a system paper so reviewers understand *roles, boundaries, and information flow*—not just a module list.

Use for: multi-agent platforms, microservice ML pipelines, event-driven matching, explainable recommendation systems.

## Section roles

1. **Problem in production terms** — Who acts (candidate, employer, admin)? What fails in monolithic or black-box matchers?
2. **Design principles** — Separation of concerns, single ownership per agent/store, auditability, offline vs online paths.
3. **Architecture figure (mandatory early)** — Block diagram: agents, stores, event bus, API gateway, scoring path. Caption must be self-contained.
4. **Agent responsibilities** — One subsection per agent: owns / does not own / triggers / consumes events.
5. **Matching / core algorithm** — Separate from architecture: inputs, signals, fusion, constraints, explanation object.
6. **Implementation snapshot** — Stack, corpus size, demo vs research modes—without turning into a README.

## Per-agent paragraph template

- **Role:** one sentence.
- **Owns:** data and writes (e.g., job embeddings, profile events).
- **Does not own:** cross-boundary concerns (e.g., Candidate Agent does not rank jobs).
- **Interfaces:** REST/events consumed and emitted.

## Figure rules

- Arrows label *data* or *events*, not vague “communicates with”.
- Show offline evaluation path separately if it differs from online serving.
- If using “Matchmaking Agent”, use that name everywhere—not “engine”, “service”, “module” interchangeably.

## Claim–evidence hooks

| Claim type | Evidence needed |
|------------|-----------------|
| Modular / maintainable | Agent boundary table + event list |
| Explainable | Explanation schema + UI or example JSON |
| Scalable / efficient | Latency table or complexity discussion (numbers) |
| Better matching | Offline metrics + ablation (see experiments.md) |

## Common failures

- Architecture section that duplicates Method without boundaries.
- Three agents drawn but only one described in text.
- “Multi-agent” label with no inter-agent protocol or event semantics.
- Hiding the matcher inside Employer or Candidate agent without justification.

## Terminology (systems papers)

- **Agent** — autonomous role with owned state (use consistently).
- **Corpus / pool** — searchable collection (define size and update policy once).
- **Session / query** — one match run (define inputs and outputs).
- **Explanation** — structured object, not prose-only “we explain matches”.
