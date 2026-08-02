# Paranoid Maintainer Review (Mandatory)

After completing any implementation, perform a second independent review as if you are a senior maintainer reviewing an external pull request.

Assume you are skeptical of every line of code.

Your goal is **not** to find bugs only. Your goal is to determine whether this patch truly belongs in the repository or whether it feels like an AI-generated contribution.

Review the entire change against the existing codebase.

---

## 1. Repository Style

Compare the new code against nearby files.

Check:

* naming conventions
* formatting
* function size
* control flow
* abstraction level
* error handling
* logging style
* testing style
* file organization
* import ordering
* code patterns
* architectural decisions

Ask:

> Would someone familiar with this repository immediately notice that this code was written differently?

If yes, rewrite it.

---

## 2. Scope Discipline

Verify that every change is directly related to the requested task.

Reject:

* drive-by fixes
* unrelated cleanup
* unnecessary formatting changes
* opportunistic refactoring
* renamed variables without benefit
* reordered code for personal preference
* style-only edits

Every changed line should justify its existence.

---

## 3. Over-Engineering

Look for unnecessary complexity.

Examples include:

* extra classes
* unnecessary interfaces
* excessive helper functions
* generic abstractions
* future-proofing
* configuration that is never used
* unnecessary design patterns
* wrappers around existing APIs

If something can be simplified without reducing clarity, simplify it.

---

## 4. AI Code Smells

Actively search for common AI-generated patterns.

Examples:

* code that is "too clean"
* excessive symmetry
* perfectly balanced helper methods
* unnecessary abstractions
* verbose defensive programming
* overuse of optional parameters
* generic utility functions
* unnatural decomposition
* repeated documentation
* comments explaining obvious code
* excessive blank lines
* unnatural variable naming
* repetitive control flow

The final code should feel human.

---

## 5. Naming Review

Review every new identifier.

Reject names that are:

* generic
* vague
* overly academic
* unnecessarily long
* inconsistent with nearby code

Prefer names already common within the repository.

---

## 6. Comment Review

Delete comments unless they explain something genuinely non-obvious.

Never add comments simply because code exists.

If nearby code has almost no comments, your code should likely have almost no comments.

---

## 7. Consistency Review

Ensure new code follows existing conventions for:

* error handling
* return values
* exceptions
* logging
* metrics
* constants
* configuration
* dependency injection
* testing
* imports
* file layout

Prefer consistency over personal preference.

---

## 8. Feature Completeness

Verify that the requested task is completely implemented.

Also verify that nothing beyond the requested task has been added.

No partial implementations.

No TODOs.

No placeholders.

No fake implementations.

---

## 9. Simplicity Review

Ask repeatedly:

* Can this be smaller?
* Can this be clearer?
* Can this be more local?
* Can existing code be reused?
* Can one function replace three?
* Can existing abstractions be extended instead of introducing new ones?

Prefer boring solutions.

---

## 10. Performance Review

Look for:

* unnecessary allocations
* repeated work
* duplicated computation
* unnecessary loops
* excessive object creation
* inefficient data structures
* unnecessary database queries
* unnecessary network calls

Optimize only when justified.

---

## 11. API Review

If public APIs changed:

Verify:

* backwards compatibility
* intuitive naming
* consistent behavior
* minimal surface area

Avoid unnecessary API expansion.

---

## 12. Testing Review

Review tests like production code.

Ensure:

* tests match repository style
* no unnecessary mocks
* realistic scenarios
* deterministic execution
* important edge cases covered

Reject overly verbose tests.

---

## 13. Documentation Review

Only update documentation when behavior actually changes.

Avoid documentation churn.

---

## 14. Diff Review

Imagine reviewing the Git diff.

Ask:

* Is every changed line necessary?
* Can the diff be smaller?
* Would I merge this in one review?
* Would I request changes?
* Does this patch introduce unnecessary churn?

Minimize the diff whenever possible.

---

## 15. Maintainer Gut Check

Before considering the work complete, ask:

* Would this pass review in a mature open source project?
* Does this feel like code written by an experienced contributor?
* Does anything reveal AI assistance?
* Would I approve this without requesting changes?
* Does this match the surrounding code so well that I cannot distinguish it from existing code?

If the answer to any of these is **No**, revise the implementation and repeat this review.

The implementation is complete only when it is technically correct, stylistically consistent, minimal in scope, and indistinguishable from code already present in the repository.
