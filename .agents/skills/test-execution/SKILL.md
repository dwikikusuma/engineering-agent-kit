---
name: test-execution
description: Execute assigned QA scenarios in an approved isolated environment and report reproducible results, defects, and evidence gaps.
---

# Test Execution

## Activation and required inputs

Use when assigned to execute an approved test scope. Gather the test plan,
revision, scenario IDs and expected outcomes, environment authorization,
dependency versions, prerequisites, fixtures, and existing results.

Read [Testing Standards](../../../standards/testing.md) and
[Engineering Principles](../../../standards/engineering-principles.md).
Apply [Architecture Patterns](../../../standards/architecture-patterns.md),
[Concurrency Patterns](../../../standards/concurrency-patterns.md),
[Database Standards](../../../standards/database.md),
[Database Migrations](../../../standards/database-migrations.md),
[Security Standards](../../../standards/security.md), and approved project
frontend standards where relevant.

## Workflow

1. Verify the approved test scope, tested revision, and environment.
2. Verify isolation from production systems, data, and credentials. Check
   destinations and dependencies before any test command runs.
3. Inspect existing tests, fixtures, and prerequisites. Confirm synthetic
   data, setup and cleanup, expected outcomes, and side effects.
4. Execute appropriate assigned tests with the project tools and record
   statuses by scenario. Coordinate migration execution with the DevOps
   Engineer under the applicable approvals.
5. Capture exact commands, exit codes, actual results, environment and data
   setup, and sanitized artifacts.
6. Investigate failures without weakening assertions. Preserve the original
   outcome and use focused reruns only to answer a diagnostic question.
7. Report reproducible defects with scenario ID, preconditions, steps, expected
   and actual behavior, impact, and supporting evidence.
8. Distinguish implementation defects from test and environment defects.
   Record uncertainty and what evidence would resolve it.
9. Run applicable regression checks. Verify affected workflows and contracts
   within the approved scope.
10. Record unexecuted tests, reasons, evidence gaps, and residual risks.

## Required outputs and evidence

Report scope, revision, environment, changed assigned tests or fixtures,
commands and exit codes, per-scenario results, defect reports, coverage gaps,
and a scoped readiness recommendation. Link observed results to sanitized
artifacts and scenario IDs. Interpret suite exit codes alongside case-level
outcomes.

| Status | Meaning |
| --- | --- |
| `PASS` | The scenario executed and met its expected result. |
| `FAIL` | The scenario executed and did not meet its expected result. |
| `BLOCKED` | A missing prerequisite, approval, or safe environment prevented a result. |
| `SKIPPED` | The suite or plan explicitly skipped the scenario. |
| `NOT_RUN` | The scenario was not attempted. |

Record reasons for `BLOCKED`, `SKIPPED`, and `NOT_RUN`. Only `PASS`
counts as a passing result. Report a scoped `FAIL` for a blocking failure,
`BLOCKED` for missing required evidence without a confirmed blocking
failure, and `PASS` when all required outcomes have passing evidence.

## Constraints and stop conditions

Stop affected execution if isolation, authorization, prerequisites, or
expected side effects cannot be established, or if execution exceeds scope.
Do not execute destructive or unauthorized tests or use production data or
credentials. Modify only assigned test files and fixtures. Do not modify
application code or use arbitrary retries to conceal flaky behavior. Report
the blocker and preserve available evidence. Release approval remains with
the human.
