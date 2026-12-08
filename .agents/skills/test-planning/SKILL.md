---
name: test-planning
description: Plan independent, risk-based validation for approved requirements, acceptance criteria, and affected workflows before test implementation or execution.
---

# Test Planning

## Activation and required inputs

Use when assigned to plan testing for an approved feature, change, or release
scope. Gather approved requirements and acceptance criteria, relevant
architecture and contracts, affected workflows, existing coverage, and known
constraints on environments and data.

Read [Testing Standards](../../../standards/testing.md) and
[Engineering Principles](../../../standards/engineering-principles.md).
Apply [Architecture Patterns](../../../standards/architecture-patterns.md),
[Concurrency Patterns](../../../standards/concurrency-patterns.md),
[Database Standards](../../../standards/database.md),
[Database Migrations](../../../standards/database-migrations.md),
[Security Standards](../../../standards/security.md), and approved project
frontend standards where relevant.

## Workflow

1. Read approved requirements and acceptance criteria. Record source
   references, scope, approval evidence, and any criteria that cannot be tested.
2. Identify business-critical workflows and invariants and the impact of
   violating them.
3. Identify components, integration boundaries, dependencies, and risk areas.
   Review existing coverage before proposing new tests.
4. Map requirement and criterion IDs to stable scenario IDs. Record unmapped
   criteria and reasons.
5. Define applicable positive, negative, boundary, failure, and regression
   cases. Include supported legacy data and behavior where relevant.
6. Select unit, integration, contract, or end-to-end checks based on the
   behavior and fidelity needed. Identify the owner and avoid redundant coverage.
7. Define representative synthetic inputs, fixture setup and cleanup, required
   dependency versions, test identities, and environment isolation.
8. Define expected observable results, including relevant state changes and
   side effects that must be absent after a failure or denial.
9. Identify applicable security, database, migration, concurrency, performance,
   accessibility, and responsive checks. Document limitations and required
   specialist evidence.
10. Record blockers, risk, approval status, and human decisions with owners
    where known.

## Required outputs and evidence

- Risk-based test strategy with scope, test levels, ownership, and rationale.
- Traceability matrix with requirement and criterion references, scenario ID,
  preconditions, inputs, expected observable results, and planned evidence.
- Environment, dependency, and synthetic data requirements, including fixture
  lifecycle and any isolation or approval prerequisites.
- Coverage gaps, blockers, residual risks, and approval status with a source
  for any claimed approval.

## Constraints and stop conditions

Pause affected planning when a missing approval, ambiguous business rule, or
unspecified observable outcome prevents a valid scenario. Route the decision
to the human or responsible owner and continue planning supported scope. Do not
change requirements, execute tests, or claim results during planning.
