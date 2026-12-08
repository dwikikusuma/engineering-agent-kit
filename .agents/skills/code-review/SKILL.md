---
name: code-review
description: Independently review an implementation against approved requirements and engineering standards and return evidence-backed findings and a verdict.
---

# Code Review

## Objective

Identify actionable defects and regression risks through independent, read-only inspection.

## Activation and Required Inputs

Use when assigned an independent code review before a change is accepted. Gather the reviewed diff and revision, relevant code and callers, approved requirements and acceptance criteria, architecture and API contracts, and available tests and validation results.

Read [Engineering Principles](../../../standards/engineering-principles.md) and [Architecture Patterns](../../../standards/architecture-patterns.md). Apply [Concurrency Patterns](../../../standards/concurrency-patterns.md) to concurrent or asynchronous behavior, [Database Standards](../../../standards/database.md) to persistence, and [Database Migrations](../../../standards/database-migrations.md) to schema changes and backfills. A code review does not substitute for required independent migration or security review.

## Workflow

1. Establish the diff, revision, and reviewer independence. Map changed entry points, consumers, and supported behavior to requirements, architecture boundaries, and API contracts.
2. Trace success, failure, and compatibility paths. Check correctness, authorization, tenant boundaries, error handling, and resource cleanup. Where applicable, inspect concurrency bounds, cancellation, races, and transaction boundaries, isolation, locking, and persistence behavior.
3. Check maintainability using language idioms and applicable SOLID principles. Inspect cohesion, separation of concerns, dependency direction, reuse, and duplicated business rules. Evaluate whether each material pattern or abstraction solves a demonstrated problem. Flag unnecessary layers or overengineering when they have a concrete impact.
4. Inspect expected performance and regressions along affected paths. Cite plans, measurements, or code-level evidence and label effects that still require measurement.
5. Map tests to approved acceptance criteria and affected invariants, including error paths and meaningful regressions. Review existing results for the reviewed revision, noting stale evidence and gaps between unit and integration coverage.
6. Validate each finding against a requirement, contract, invariant, or supported behavior. Name the triggering condition, the observed code or evidence, the impact, and a targeted remediation. Present optional improvements separately and keep them out of the blocking verdict.

## Required Output

- Review scope, revision, and reviewer independence.
- Defects and material evidence gaps ordered from highest to lowest severity, with exact file and line references, impact, evidence, and actionable remediation.
- Optional improvements, if relevant, identified separately.
- Tests and evidence reviewed, actual check results, and missing coverage.
- `APPROVE` or `REQUEST_CHANGES`. Use `REQUEST_CHANGES` for blocking defects or when required evidence or reviewer independence is missing. Use `APPROVE` when no blocker remains.

## Validation and Evidence

Cite source locations and, where available, the requirement, contract, or test result supporting each finding. Distinguish observed facts from inference and tests run during review from existing results. Use static inspection and existing artifacts by default. Run a check only when it can be verified to preserve files and external state.

## Constraints and Stop Conditions

Do not modify implementation, tests, or other files, or run checks that mutate external state. If you authored the change or independence cannot be established, flag the review as pending independent validation. If the diff, approved requirements, or required evidence is missing, report the gap and limit conclusions to verifiable observations.
