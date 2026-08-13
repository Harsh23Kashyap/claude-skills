---
name: sdd-spec-generator
description: 'Generates a TDD + Spec-Driven Development document from any LLD, design doc, or implementation plan. Produces behavioral specs (Given/When/Then), design pattern contracts (Creational/Structural/Behavioral mapped to code), test manifests, interface contracts, pipeline flow diagrams, and a spec-traced CR plan. MANDATORY GATE - agent must discuss design patterns with user across all 3 GoF categories before generating. Use when user says "generate SDD spec", "convert this to TDD", "spec-driven doc from this design", or provides a design doc URL.'
---

# SDD Spec Generator Skill

## Overview

Takes a design document (LLD, HLD, implementation plan, or design doc) as input and produces a **Spec-Driven Development document** — a structured artifact where behavioral specifications drive the implementation and testing strategy.

The output is NOT implementation code. It's the **contract layer** between design and code that:
- Defines WHAT each component must do (Given/When/Then specs)
- Maps specs to test methods (test manifest)
- Defines interface contracts (stable API surface)
- Traces specs → tests → CRs (coverage proof)
- Documents pipeline flows as step chains with explicit gates

## Trigger Phrases

- "generate SDD spec"
- "convert this to TDD"
- "spec-driven doc from this design"
- "create behavioral specs from this LLD"
- "TDD+SDD spec for [link/file]"
- Any message containing a design doc URL + context suggesting spec generation

## Parameters

| Parameter | Required | Default | Description |
|-----------|----------|---------|-------------|
| `source` | Yes | — | Path to file, Quip URL, or SharePoint URL of the design document |
| `output_path` | No | Same dir as source | Where to write the generated spec |
| `max_crs` | No | 7 | Maximum number of CRs in the plan (merges small CRs) |
| `language` | No | Auto-detect | Primary language: `java`, `python`, `typescript` (affects test naming conventions) |

## Process

### Step 1: Read the Source Document

**Tool:** `ReadInternalWebsites` (for URLs) or `read` (for local files).

Read the entire document. Extract:
- Business context and success criteria
- Components (classes, services, handlers, infra)
- Data flow (input → processing → output)
- Design patterns mentioned
- Existing test plan (if any)
- CR plan or task breakdown (if any)

### Step 2: Identify Specifiable Components

Classify each component into one of:

| Component Type | Spec Style | Example |
|---------------|------------|---------|
| Data model / DTO | Deserialization + field contract | "JSON with field X deserializes to type Y" |
| Validator / Rule | Given/When/Then per rule | "Given missing field, when validated, then invalid" |
| Handler / Orchestrator | Pipeline step chain | "Step 1 → Step 2 → Gate → Step 3" |
| Strategy / Interface | Contract (method signatures + invariants) | "isScoreValid MUST be stateless" |
| Infrastructure (CDK) | Resource existence + config assertions | "Bucket X exists with KMS encryption" |
| Observability | Metric emission contracts | "On success, emit MetricX with dimensions" |

### Step 2.5: Design Pattern Discussion (MANDATORY GATE)

**⚠️ HARD GATE — The agent MUST NOT proceed to Step 3 until this step is complete.**

Before generating the spec, the agent MUST explicitly ask the user about design patterns across ALL THREE GoF categories. The agent does not get to decide patterns unilaterally — the user's architectural intent drives the structure.

#### Agent Prompting Sequence

The agent MUST ask the user:

> **"Before I generate the spec, I need to understand the structural design you're envisioning. For this system, let's discuss patterns across three dimensions:**
>
> **1. Creational — How are objects/components created?**
> (e.g., Factory, Builder, Singleton, Dependency Injection, Abstract Factory)
> - Who creates the adapters/handlers/stages?
> - Is there a composition root / factory function?
> - How is configuration → concrete class mapping handled?
>
> **2. Structural — How are components composed and connected?**
> (e.g., Adapter, Facade, Composite, Decorator, Proxy, Bridge)
> - How do external APIs get abstracted?
> - What's the class hierarchy? (inheritance vs composition)
> - Are there wrapper layers (logging, caching, retry around core logic)?
>
> **3. Behavioral — How do components interact and communicate?**
> (e.g., Strategy, Template Method, Observer, Chain of Responsibility, Command, State, Mediator)
> - How is the algorithm structured? (fixed steps with variable parts? pluggable strategies?)
> - How are cross-cutting concerns applied? (middleware chain? hooks? decorators?)
> - How does data flow between stages? (orchestrator? event-driven? pipeline?)
>
> **What patterns are you thinking for each category? If you're unsure on any, I can suggest based on the design doc."**

#### Agent Behavior After User Response

| User Response | Agent Action |
|---------------|-------------|
| User provides clear pattern choices for all 3 categories | Document as-is; proceed to Step 3 |
| User provides some patterns, unsure on others | Agent suggests for the gaps with justification; user confirms/rejects; iterate until all 3 covered |
| User says "you decide" / "suggest something" | Agent proposes patterns for all 3 categories with trade-offs; user must explicitly confirm before proceeding |
| User provides patterns that conflict with the design doc | Agent flags the conflict explicitly ("Your design has N backends — Strategy fits better than hardcoded if/else. Here's why..."); resolve before proceeding |

#### What Gets Documented (§5.5 in Output)

Once agreed, the agent documents the pattern decisions in a structured format that maps directly to code structure:

```markdown
## §5.5 Design Pattern Contracts

### 5.5.1 Creational Patterns

| PAT-C{N} | Pattern | Applies To | Code Structure | Invariant |
|-----------|---------|-----------|----------------|-----------|
| PAT-C01 | Factory | Pipeline composition | `factory.py::create_pipeline()` → returns `PipelineOrchestrator` | Single composition root; no adapter instantiation outside factory |
| PAT-C02 | Dependency Injection (Guice) | Handler construction | `VASEnrollmentDataHandler(@Inject ctor)` | All deps via constructor; no-arg ctor delegates only |
| PAT-C03 | Builder | Config objects | `VASDataExecutionStatus.builder()...build()` | Immutable after build; validate() called in build() |

### 5.5.2 Structural Patterns

| PAT-S{N} | Pattern | Applies To | Code Structure | Invariant |
|-----------|---------|-----------|----------------|-----------|
| PAT-S01 | Adapter | External API wrappers | `adapters/{backend}.py` implements `{ABC}` | Adapter knows NOTHING about hooks/metrics/pipeline; pure backend translation |
| PAT-S02 | Facade | VASDataHandler base | Abstract class exposes 6 helpers; subclass uses subset | Subclass MUST NOT override base helpers; only abstract methods |
| PAT-S03 | Decorator/Middleware | Hook chain | `StageHook.around()` wraps adapter calls | Hooks compose; inner hook doesn't know about outer; no exception swallowing |

### 5.5.3 Behavioral Patterns

| PAT-B{N} | Pattern | Applies To | Code Structure | Invariant |
|-----------|---------|-----------|----------------|-----------|
| PAT-B01 | Template Method | Handler pipeline | `VASDataHandler.handle()` defines algorithm; subclass provides hooks via abstract methods | Algorithm shape (read→validate→write→status→metrics) is FIXED in base |
| PAT-B02 | Strategy | Model selection | `BedrockLargeModelAdapter` + sub-adapters selected by config key | Adding a new model = new sub-adapter class + registry entry; no orchestrator change |
| PAT-B03 | Chain of Responsibility | Hook execution | `_execute_with_hooks(stage, hooks, fn, *args)` | Each hook decides pass-through or intercept; order matters (first = outermost) |
| PAT-B04 | Observer | Metrics emission | `emitSuccessMetrics()` / `MetricsHook.around()` | Metric emission MUST NOT affect control flow; failure to emit = log warning, not exception |

### 5.5.4 Pattern → Code Structure Mapping

This table maps each pattern to the EXACT code artifact it governs:

| Code Artifact | Type | Governed By | Extension Point |
|---------------|------|-------------|-----------------|
| `pipeline/factory.py` | Module | PAT-C01 (Factory) | Add new pipeline config → new factory path |
| `pipeline/adapters/` | Package | PAT-S01 (Adapter) | Add new backend → new file in this package |
| `pipeline/stages/` | Package | PAT-B01 (Template Method) | Stage shape is sealed; only adapter selection varies |
| `pipeline/hooks/` | Package | PAT-B03 (Chain of Responsibility) | Add new cross-cutting concern → new Hook class |
| `pipeline/interfaces.py` | Module | PAT-S01 + PAT-B02 | ABCs live here; concrete impls in adapters/ |
| `core/config.py` | Module | PAT-C03 (Builder) | New config field → validate() updated |
| `serving/` | Package | PAT-S02 (Facade) | Thin HTTP layer; MUST NOT contain business logic |

### 5.5.5 Anti-Patterns (What the Implementation MUST NOT Do)

| ID | Anti-Pattern | Why It's Wrong | What To Do Instead |
|----|-------------|----------------|-------------------|
| ANTI-01 | Adapter instantiation outside factory | Bypasses hooks/metrics; creates untraceable instances | Always go through `create_pipeline()` |
| ANTI-02 | Business logic in stage classes | Stages are structural glue, not logic containers | Logic lives in adapters |
| ANTI-03 | Hook that swallows exceptions | Breaks retry semantics for upstream hooks | Hooks MUST re-raise after their work |
| ANTI-04 | God constructor (manual Guice wiring in handler body) | 10+ field assignments = untestable, duplicated across handlers | Use `@Inject` + module bindings |
| ANTI-05 | Inheritance for code reuse (not polymorphism) | Creates fragile base class problem | Prefer composition; use inheritance only when LSP holds |
| ANTI-06 | Pattern without second use case | Premature abstraction; adds indirection with no payoff | Concrete class now; extract interface when 2nd impl arrives |
```

#### Validation Rule (enforced by agent)

```
For each component in §3 (Behavioral Specs):
  Assert: at least one PAT-{C|S|B}xx in §5.5 governs its structure
  Assert: the "Code Structure" column names a concrete file/class/module

If any component has no governing pattern → ask user: "What pattern governs {component}? Or is it intentionally pattern-free (procedural)?"
```

### Step 3: Generate the SDD Document

Produce the document using the **Output Template** (see `references/sdd-template.md`).

Sections to generate (in order):

1. **§1 Business Context** — Restate problem + testable success criteria
2. **§2 SDD Philosophy** — Core principle, source+test tree layout, workflow
3. **§3 Behavioral Specifications** — GWT specs per component type:
   - Models (deserialization, field contracts)
   - Validators (rule-by-rule specs)
   - Handlers (orchestration specs)
   - Pipeline flows (step chains with gates)
   - Pipeline interaction diagram
   - Pipeline-level behavioral specs (idempotency, gating, error propagation)
4. **§4 Test Specifications** — Test file manifest, method names, mock strategy, fixtures
5. **§5 Interface Contracts** — Stable API surface (ABCs, interfaces, sealed methods)
6. **§5.5 Design Pattern Contracts** — Creational + Structural + Behavioral patterns mapped to code structure (from Step 2.5 discussion)
7. **§6 Infrastructure Specs** — CDK resource contracts
8. **§7 Observability Specs** — Metrics + alarm contracts
9. **§8 Integration Test Specs** — E2E test matrix
10. **§9 CR Plan** — Merged CRs with spec traceability + coverage proof
11. **§10 Decisions** — Carry forward from source
12. **§11 NFRs & SLAs** — Latency targets, error codes, status codes, scaling model
13. **§12 Configuration Hierarchy** — Multi-env config layers (if applicable)
14. **§13 Rollback & Verification** — Undo strategy, post-CR verification steps, code quality
15. **§14 Open Items** — Blockers and owners

### Step 4: Validate Coverage

Before finalizing, run this check:

```
For each spec ID in §3:
  Assert: at least one CR in §9 references this spec
  Assert: at least one test method in §4 enforces this spec

If any spec is uncovered → flag it explicitly
```

### Step 5: Output (Multi-File Structure — MANDATORY)

The spec MUST be output as a **directory with 5 files**, not a single monolithic document. This structure is mandatory for any spec exceeding 200 lines.

#### Output Directory Structure

```
{output_path}/{project-name}-Spec/
├── README.md              — Index, navigation table, spec ID reference
├── business_context.md    — WHY: §1 Business Context, §10 Decisions, §11 NFRs, §12 Config, §14 Open Items
├── architecture.md        — HOW: §2 Source/Test Layout, §5.5 Design Patterns, §6 Infra, §13 Rollback
├── specification.md       — WHAT: §3 Behavioral Specs, §4 Tests, §7 Observability, §8 Integration, §9 CR Plan, Appendix
└── interface_contract.md  — CONTRACT: §5 API Schemas, Interfaces, DAO, Exceptions, DDB POJOs
```

#### File Responsibilities

| File | Sections | Audience | Question it answers |
|------|----------|----------|-------------------|
| `README.md` | Index only | Everyone | "Where do I find X?" |
| `business_context.md` | §1, §10, §11, §12, §14 | PM, leadership, new engineers | "WHY does this exist? WHAT are the constraints?" |
| `architecture.md` | §2, §5.5, §6, §13 | Engineers implementing or reviewing | "HOW is the code structured? WHICH patterns govern it?" |
| `specification.md` | §3, §4, §7, §8, §9, Appendix | Engineers writing code + tests | "WHAT must each component DO? HOW is it tested?" |
| `interface_contract.md` | §5 (full, including §5.1-§5.7) | API consumers, cross-team integrators | "WHAT is the stable API surface? WHAT are the schemas?" |

#### README.md Required Sections

1. **Header** — Project name, source doc link, language, style
2. **Document Structure table** — file → contents → "when to read"
3. **Quick Navigation table** — "Need to..." → link to specific file + section
4. **Spec IDs Reference table** — prefix → domain → which file it lives in

#### Cross-References

Each file (except README) MUST start with:
```markdown
**Related:** [business_context.md](./business_context.md) | [architecture.md](./architecture.md) | [specification.md](./specification.md) | [interface_contract.md](./interface_contract.md)
```

#### Why Multi-File (enforce this when user asks "why not one file?")

- **Single file > 500 lines is unreadable** — no one reads a 1400-line spec end-to-end
- **Different audiences** — PM reads business_context, not interface_contract; API consumer reads interface_contract, not architecture
- **Merge conflicts** — single file means every edit conflicts; split files allow parallel work on different sections
- **Agentic consumption** — AI agents can load only the file relevant to their task (e.g., load interface_contract.md when generating API code, not the full spec)

#### Multi-Spec Variant (Shared Architecture, Multiple Pipelines/Phases)

When a project has **multiple components sharing the same architecture** (e.g., ETL pipelines, ingestion handlers, microservices from a common template), use this extended structure:

```
{output_path}/{project-name}-Spec/
├── README.md                          — Index for ALL specs + shared navigation
├── business_context.md                — Shared: WHY (same across all pipelines/phases)
├── architecture.md                    — Shared: HOW (common patterns, shared base classes, template structure)
├── specification.md                   — Shared: behavioral specs for common/base components only
├── interfaces/
│   ├── interface_contract_{pipeline_1}.md    — Pipeline-specific: API schema, data models, stage config
│   ├── interface_contract_{pipeline_2}.md    — Pipeline-specific: different data types, validation rules
│   ├── interface_contract_{pipeline_3}.md    — Pipeline-specific: ...
│   └── ...
└── specs/                             — (optional) Pipeline-specific behavioral specs if they diverge
    ├── specification_{pipeline_1}.md
    └── specification_{pipeline_2}.md
```

**Rules for shared-architecture projects:**

1. **README.md** — covers ALL pipelines. Has a "Pipelines/Phases" table listing each with its interface file link.
2. **business_context.md** — ONE file. Shared problem statement, tenets, NFRs. If a pipeline has unique NFRs, add a sub-section per pipeline.
3. **architecture.md** — ONE file. Shared patterns (e.g., AbstractDynamoDBDao, base handler, hook chain). Describes the TEMPLATE, not the instances.
4. **interfaces/interface_contract_{name}.md** — ONE PER PIPELINE/PHASE. Contains:
   - Pipeline-specific data models (POJOs, schemas)
   - Pipeline-specific validation rules
   - Pipeline-specific API contract (input/output shapes)
   - Pipeline-specific DDB table schema (if different per pipeline)
   - Pipeline-specific stage configuration (which hooks, which adapters)
5. **specification.md** (shared) — behavioral specs for base/common classes (e.g., `VASDataHandler` base, shared hooks, shared DAO). Specs that apply to ALL pipelines.
6. **specs/specification_{name}.md** (optional) — only created when pipeline-specific behavioral specs diverge from the shared base. If a pipeline's behavior is fully described by the shared spec + its interface contract, no pipeline-specific spec file is needed.

**Example: VAS Data Ingestion (2 pipelines sharing architecture)**

```
VAS-DataIngestion-Spec/
├── README.md
├── business_context.md                          — EU VAS problem, tenets, NFRs (shared)
├── architecture.md                              — VASDataHandler base, hook chain, AbstractDynamoDBDao, Guice DI (shared)
├── specification.md                             — VASDataHandler base specs, MetricsHook specs, DAO base specs (shared)
├── interfaces/
│   ├── interface_contract_enrollment.md         — VASEnrollmentData POJO, enrollment validation rules, enrollment key structure, triggerPerformanceIfPending logic
│   └── interface_contract_performance.md        — VASPerformanceData POJO, performance validation rules, enrollment-dependency lookup, scoring logic
└── specs/
    └── specification_performance.md             — (only if performance has unique behavioral specs not covered by shared spec)
```

**When to use this variant:**
- 2+ pipelines/handlers share a common base class or template
- Same design patterns apply across all (DI, hooks, DAO inheritance)
- Data models differ per pipeline but the processing flow is the same shape
- CR plan is per-pipeline but architecture decisions are shared

**Agent prompt:** If the source design document describes multiple pipelines/ETL jobs/handlers that share a common pattern, the agent MUST ask:
> "This design has N pipelines sharing common architecture. Should I create a shared spec with per-pipeline interface contracts in `interfaces/`, or are these different enough to warrant fully separate spec directories?"

## Rules

### Spec Writing Rules

1. **Every spec MUST be testable** — if you can't write a test for it, it's not a spec
2. **Specs use Given/When/Then** — no vague descriptions
3. **Specs reference concrete values** — "score=1051" not "score above range"
4. **Edge cases are first-class specs** — null, empty, boundary values get their own SPEC-ID
5. **Pipeline specs define gates** — each step has explicit PASS/FAIL/DEFER behavior
6. **No implementation ALGORITHMS in specs** — describe WHAT behavior, never HOW logic works internally
7. **Design patterns ARE part of the spec** — pattern choices constrain class hierarchy, package structure, and extension points. They are structural contracts, not implementation details. §5.5 is mandatory for any system with >2 components.
8. **Every orchestrator/handler MUST have a pattern contract** — behavioral specs say WHAT happens; pattern contracts say HOW it's structured. Neither replaces the other.
9. **Pattern contracts define extension points** — "to add a new vendor, implement X interface and register in Y factory" is a pattern contract. "Handler processes vendors" is a behavioral spec.
10. **Anti-patterns are first-class** — §5.5.5 documents what the implementation MUST NOT do. Reviewers enforce anti-patterns with the same weight as specs.

### CR Plan Rules

1. **Max CRs = `max_crs` parameter** (default 7) — merge small scopes
2. **Every CR has a "Specs Satisfied" column** — traceability
3. **No `~Lines` column** — line count is implementation detail, not spec
4. **Use Size tiers** — S (≤1 page review), M (1–2 pages), L (up to 2 pages max)
5. **Source + tests ship together** — same CR, parallel development
6. **Every CR with new classes MUST reference a PAT-ID** — "This CR implements PAT-B01 (Template Method for VASDataHandler)". If no pattern contract exists for the component, the CR is premature — go back to §5.5.
7. **Pattern-violating CRs are blocked** — if a reviewer identifies that a CR contradicts a PAT-ID or introduces an ANTI-ID violation, the CR MUST be revised before merge

### Test Manifest Rules

1. **Test method naming:** `test_{behavior}_{condition}_{expectedResult}` (Java/Python) or `it('should {behavior} when {condition}')` (TypeScript)
2. **One test class per source class** — mirror the source tree
3. **Mock only I/O boundaries** — real objects for pure logic
4. **Fixture files for sample data** — checked into test resources

### Pipeline Flow Rules

1. **Every pipeline is a numbered step chain** (STEP 1, STEP 2, ...)
2. **Each step has:** Input, Action, Output, Fail behavior
3. **Gates are explicit:** PASS → continue, FAIL → stop/DLQ, DEFER → pause/retry-later
4. **Interaction diagram** shows how pipelines connect (queues, DDB, events)
5. **Pipeline-level specs** (P01, P02, ...) define system invariants (idempotency, ordering, error propagation)

## Language-Specific Conventions

### Java
- Test class: `{ClassName}Test.java`
- Method: `test_{scenario}_{expected}()`
- Framework: JUnit 5 + Mockito
- Fixtures: `tst/resources/{feature}/`

### Python
- Test class: `test_{module_name}.py` → `class Test{ClassName}`
- Method: `test_{scenario}_{expected}()`
- Framework: pytest + unittest.mock
- Fixtures: `tests/fixtures/` or `conftest.py`

### TypeScript
- Test file: `{filename}.test.ts`
- Block: `describe('{ClassName}', () => { it('should ...') })`
- Framework: Jest
- Fixtures: `tst/fixtures/`

## Common Mistakes

**Mistake 1**: Writing specs that describe implementation ("uses HashMap internally")
**Fix**: Describe observable behavior only ("lookup by vendor returns correct validator")

**Mistake 2**: Skipping pipeline-level specs (only spec individual components)
**Fix**: Always add §3.5 with end-to-end flow + interaction diagram + system invariants

**Mistake 3**: CRs without spec traceability
**Fix**: Every CR row MUST have a "Specs Satisfied" column — if empty, the CR has no behavioral contract

**Mistake 4**: Confusing integration tests with unit tests in the manifest
**Fix**: §4 = unit tests (mocked deps), §8 = integration tests (real infra). Never mix.

**Mistake 5**: Prescribing implementation size (~Lines, ~LOC)
**Fix**: Use Size tiers (S/M/L). Actual size is emergent from development.

**Mistake 6**: Specifying behavioral contracts WITHOUT design pattern contracts
**Fix**: Behavioral specs (§3) say WHAT. Pattern contracts (§5.5) say HOW it's structured. Without §5.5, developers make ad-hoc structural decisions → 3+ revision rounds arguing about class hierarchy. Pattern contracts eliminate structural ambiguity before coding starts.

**Mistake 7**: Agent choosing patterns without asking the user
**Fix**: Step 2.5 is a HARD GATE. The agent MUST ask the user about Creational, Structural, and Behavioral patterns before generating the spec. User's architectural intent trumps the agent's suggestion.

**Mistake 8**: Documenting patterns without mapping to code structure
**Fix**: Every PAT-ID MUST have a "Code Structure" column naming the exact package/class/module/method it governs. Abstract patterns without code anchors are useless — they don't prevent the God class problem.

## Quick Reference

| Need to... | Section |
|------------|---------|
| Define what a component DOES | §3 — Behavioral Specs (GWT format) |
| Define HOW components are structured | §5.5 — Design Pattern Contracts (Creational + Structural + Behavioral) |
| Define what tests MUST exist | §4 — Test Manifest |
| Define stable API surface | §5 — Interface Contracts |
| Map patterns to packages/classes/modules | §5.5.4 — Pattern → Code Structure Mapping |
| Define what implementation MUST NOT do | §5.5.5 — Anti-Patterns |
| Show end-to-end data flow | §3.5 — Pipeline Flows |
| Prove all specs are tested | §9.2 — Coverage table |
| Plan work into CRs | §9.1 — CR table with spec + pattern refs |

## Supporting Files

### references/sdd-template.md
The full output template with placeholder sections. Copy and fill in per project.
