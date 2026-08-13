# {Project Name}: TDD + Spec-Driven Development Document

**Source:** {link to LLD/design doc}
**Style:** Spec-Driven Development
**Principle:** Specs define behavior → Source + Tests co-evolve → Green build gates merge

---

## Document Guide

| Section | What It Covers |
|---------|---------------|
| §1 | Business Context & Testable Success Criteria |
| §2 | SDD Philosophy & Source+Test Layout |
| §3 | Behavioral Specifications (per component) |
| §3.N | End-to-End Pipeline Flows (step chains, gates, interactions) |
| §4 | Test Specifications (manifest, mocks, fixtures) |
| §5 | Interface Contracts (stable API surface) |
| §5.5 | Design Pattern Contracts (Creational + Structural + Behavioral → code structure mapping) |
| §6 | Infrastructure Specs (resource contracts) |
| §7 | Observability Specs (metrics & alarms) |
| §8 | Integration Test Specs |
| §9 | CR Plan (spec-traced, size-tiered, pattern-referenced) |
| §10 | Resolved Decisions |
| §11 | NFRs & SLAs (latency, error codes, status codes, scaling) |
| §12 | Configuration Hierarchy (multi-env, if applicable) |
| §13 | Rollback & Verification |
| §14 | Open Items |

---

## §1. Business Context

### 1.1 Problem Statement

{1-2 paragraph summary of the business problem}

### 1.2 Constraints / Tenets

| Tenet | Constraint |
|-------|-----------|
| {Tenet 1} | {Constraint description} |
| {Tenet 2} | {Constraint description} |

### 1.3 Success Criteria (Testable)

| # | Criterion | How We Verify |
|---|-----------|---------------|
| SC-1 | {What must be true} | {Test/verification method} |
| SC-2 | {What must be true} | {Test/verification method} |

---

## §2. Spec-Driven Development Philosophy

### 2.1 Core Principle

```
SPEC (behavioral contract — this document)
  → SOURCE + TEST (developed in parallel, same CR)
    → GREEN BUILD (gate for merge)
      → REFACTOR (preserves green tests)
```

### 2.2 Source + Test Structure

**Source tree:**
```
{source directory tree}
```

**Test tree (mirrors source 1:1):**
```
{test directory tree}
```

---

## §3. Behavioral Specifications

### 3.1 {Layer/Component Group} — Specs

#### SPEC-{ID}: {Component Name}

```
SPEC-{ID}a: {Behavior description}
  GIVEN: {precondition}
  WHEN:  {action}
  THEN:  {expected outcome}

SPEC-{ID}b: {Edge case}
  GIVEN: {precondition}
  WHEN:  {action}
  THEN:  {expected outcome}
```

{Repeat for each component in this layer}

---

### 3.2 {Next Layer} — Specs

{Same pattern}

---

### 3.N End-to-End Pipeline Flow — Specs

#### 3.N.1 {Pipeline Name} (Rule Chain)

```
┌─────────────────────────────────────────────────────────────────────┐
│ TRIGGER: {what starts this pipeline}                                 │
└─────────────────────────────────────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────────────────────────────────────┐
│ STEP 1: {Step Name}                                                  │
│   Input:  {what this step receives}                                  │
│   Action: {what this step does}                                      │
│   Output: {what this step produces}                                  │
│   Fail:   {what happens on failure}                                  │
└─────────────────────────────────────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────────────────────────────────────┐
│ STEP 2: {Step Name} (GATE)                                           │
│   Pass:   {condition} → continue                                     │
│   FAIL:   {condition} → {failure behavior}                           │
│   DEFER:  {condition} → {pause/retry behavior}                       │
└─────────────────────────────────────────────────────────────────────┘
```

#### 3.N.2 Pipeline Interaction Diagram

```
{ASCII diagram showing how pipelines interact via queues, DBs, events}
```

#### 3.N.3 Pipeline-Level Behavioral Specs

```
SPEC-P01: {System invariant — e.g., idempotency}
  GIVEN: {precondition}
  WHEN:  {trigger}
  THEN:  {invariant holds}
```

---

## §4. Test Specifications

### 4.1 Test File Manifest

Every test file ships alongside its corresponding source file in the same CR.

```
{test directory tree with spec references}
```

### 4.2 Test Method Manifest

#### {TestClassName}

| Method | Spec |
|--------|------|
| `test_{scenario}_{expected}()` | {SPEC-ID} |

### 4.3 Mock Strategy

| Dependency | Mock? | Why |
|-----------|-------|-----|
| {Dep} | Yes/No | {Reason} |

### 4.4 Test Fixture Files

```
{fixture file tree with descriptions}
```

---

## §5. Interface Contracts

```{language}
/**
 * CONTRACT: {description}
 * {invariants, thread-safety, exception behavior}
 */
public interface {Name} {
    {method signatures}
}
```

---

## §5.5 Design Pattern Contracts

### 5.5.1 Creational Patterns

| ID | Pattern | Applies To | Code Structure | Invariant |
|----|---------|-----------|----------------|-----------|
| PAT-C01 | {Pattern name} | {What component/flow} | {package/module/class::method} | {What MUST be true structurally} |

### 5.5.2 Structural Patterns

| ID | Pattern | Applies To | Code Structure | Invariant |
|----|---------|-----------|----------------|-----------|
| PAT-S01 | {Pattern name} | {What component/flow} | {package/module/class} | {What MUST be true structurally} |

### 5.5.3 Behavioral Patterns

| ID | Pattern | Applies To | Code Structure | Invariant |
|----|---------|-----------|----------------|-----------|
| PAT-B01 | {Pattern name} | {What component/flow} | {package/module/class::method} | {What MUST be true structurally} |

### 5.5.4 Pattern → Code Structure Mapping

| Code Artifact | Type | Governed By | Extension Point |
|---------------|------|-------------|-----------------|
| {file/package path} | {Package/Module/Class/Interface/Abstract Class/Method} | PAT-{X}xx | {How to extend without modifying existing code} |

### 5.5.5 Anti-Patterns (What the Implementation MUST NOT Do)

| ID | Anti-Pattern | Why It's Wrong | What To Do Instead |
|----|-------------|----------------|-------------------|
| ANTI-01 | {Description} | {Consequence} | {Correct approach} |

---

## §6. Infrastructure Specs

```
SPEC-CDK{N}: {Resource Name}
  GIVEN: Stack deployed
  THEN:  {resource exists with specific configuration}
```

---

## §7. Observability Specs

### 7.1 Metric Contracts

| Metric Name | Emitted By | Dimensions | Spec |
|------------|-----------|-----------|------|
| {Metric} | {Component} | {dims} | SPEC-O{N} |

### 7.2 Alarm Specs

```
SPEC-A{N}: {Alarm name}
  GIVEN: {metric condition}
  WHEN:  {threshold breached}
  THEN:  {severity} alarm fires
```

---

## §8. Integration Test Specs

| # | Test | Preconditions | Actions | Assertions | Timeout |
|---|------|--------------|---------|-----------|---------|
| IT-1 | {Test name} | {setup} | {steps} | {expected} | {Ns} |

---

## §9. CR Plan

### 9.1 CR Sequence (Code + Tests in Same CR)

| CR | Scope | Specs Satisfied | Tests Delivered | Size | Status |
|----|-------|-----------------|-----------------|------|--------|
| CR-A | {scope} | {spec IDs} | {test classes} | S/M/L | {status} |

**Size key:** S = small (≤1 page review), M = medium (1–2 pages), L = large (up to 2 pages max)

### 9.2 Spec Coverage by CR

| Spec Group | Spec IDs | Covered By CR(s) |
|-----------|----------|-----------------|
| {Group} | {IDs} | CR-{X} |

**Uncovered specs = 0.** {or list gaps}

### 9.3 Parallel Development Workflow

```
1. Reference spec (this doc) for the component's behavioral contract
2. Create source file + test file in parallel (same CR)
3. Implement class methods guided by spec
4. Write test methods that enforce the spec assertions
5. Iterate until build passes (all tests GREEN)
6. Commit
```

---

## §10. Resolved Decisions

| # | Decision | Rationale | Spec Impact |
|---|----------|-----------|-------------|
| 1 | {decision} | {why} | {which spec} |

## §11. Non-Functional Requirements & SLAs

### 11.1 Performance SLAs

| Metric | Target | How We Verify |
|--------|--------|---------------|
| {e.g., Warm latency p50} | {<40s} | {Integration test / CloudWatch} |
| {e.g., Cold start} | {<5 min} | {Manual / alarm} |
| {e.g., Availability} | {99.5%} | {CloudWatch composite alarm} |
| {e.g., Error rate} | {<1%} | {Metric math alarm} |

### 11.2 Error Codes (stable across versions)

```
{ERROR_CODE_1}
{ERROR_CODE_2}
...
```

### 11.3 Status Code Matrix (if HTTP/API)

| Code | When | Retry? |
|------|------|--------|
| 200 | Success | — |
| 400 | Validation failure | No |
| 500 | Internal error | Yes with backoff |

### 11.4 Concurrency & Scaling

{Describe: workers, queue depth, scaling policy, concurrent request limit}

## §12. Configuration Hierarchy

{Only if the system has multi-environment config. Otherwise omit.}

### 12.1 {ConfigLayer1} — {what it controls}

| Field | Dev/Science | Beta | Prod |
|-------|-------------|------|------|
| {field} | {value} | {value} | {value} |

### 12.2 {ConfigLayer2}

| Field | UseCase A | UseCase B |
|-------|-----------|-----------|
| {field} | {value} | {value} |

## §13. Rollback & Verification

### 13.1 Rollback Strategy

{How to undo a bad CR: single-commit revert, blue/green, etc.}

### 13.2 Verification Steps (after risky CRs)

| After CR | Verify |
|----------|--------|
| {CR-X} | {command or check to run} |

### 13.3 Code Quality Standards

{Tooling config (formatter, linter, type checker), conftest pattern, mandatory patterns}

## §14. Open Items

| # | Item | Impact | Owner | Status |
|---|------|--------|-------|--------|
| 1 | {item} | {impact} | {owner} | {status} |

---

## Appendix: Spec Traceability Matrix

| Spec ID | Component | Test Class | CR |
|---------|-----------|-----------|-----|
| {ID} | {Component} | {TestClass} | CR-{X} |

---

## Output File Split Guide

When generating the spec, split the above sections into 5 files:

| File | Contains These Sections |
|------|------------------------|
| `README.md` | Document Structure table + Quick Navigation + Spec IDs Reference (generated from all sections) |
| `business_context.md` | §1, §10, §11, §12, §14 |
| `architecture.md` | §2, §5.5, §6, §13 |
| `specification.md` | §3, §4, §7, §8, §9, Appendix |
| `interface_contract.md` | §5 (§5.1 through §5.7 inclusive) |
