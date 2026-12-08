---
name: task-decomposition
description: Turn an engineering objective into bounded specialist task contracts with observable criteria, file ownership, risks, and dependency edges.
---

# Task Decomposition

## Activation and required inputs

Use when work needs multiple owners, distinct approvals, or independent
verification. Gather the objective, requirements and approval status,
affected components, delivery constraints, and known interfaces. Use the
[task template](../../../templates/TASK.md.template) and
[Orchestration Standard](../../../standards/agent-orchestration.md).

## Workflow

1. Trace each required outcome to an observable acceptance criterion.
   Record unknown business decisions and their owners. Split exploration
   from implementation when the result could change scope.
2. Size each task around a coherent outcome one specialist can validate and
   hand off. Split when ownership, risk, approvals, or input readiness differ.
   Keep tightly coupled changes under one owner when splitting would break an
   invariant or require concurrent changes to a shared contract.
3. Define inputs and outputs, read/write paths, owned files, non-goals,
   validation requirements, relevant skills, and the risk with applicable
   human approvals. Assign independent review to a non-author.
4. Draw prerequisite edges for artifacts, decisions, and approvals. Record
   the condition for each optional branch and the inputs a join must receive.
   Resolve cycles before dispatch and identify the critical path.
5. Compare resource and ownership needs when proposing parallel work.
   Check for mutable shared inputs, overlapping paths and generated
   outputs, and isolation for writers. Keep dependent or conflicting
   tasks sequential and prioritize work that unblocks the critical path.

## Required output

Return task contracts, a dependency graph, clear ownership and acceptance
criteria, and a schedule identifying parallel candidates, open approvals,
and blocked work with its resume condition.
