---
name: architecture-design
description: Design or revise system boundaries, component responsibilities, and logical contracts from approved requirements for human approval.
---

# Architecture Design

## Objective

Produce a traceable design that meets approved requirements with the fewest justified components and dependencies.

## Activation and Required Inputs

Use when approved requirements call for a new architecture or a material change to boundaries, dependencies, or integration contracts. Gather the approved requirements and acceptance criteria, approval evidence, project constraints, and available architecture, ADRs, code, and consumer contracts. For a new system, record which existing-system inputs are inapplicable.

Read the [Engineering Principles](../../../standards/engineering-principles.md) and [Architecture Patterns](../../../standards/architecture-patterns.md). Apply the [Concurrency Patterns](../../../standards/concurrency-patterns.md) to concurrent or asynchronous flows, the [Database Standards](../../../standards/database.md) to persistence boundaries, and the [Database Migrations](../../../standards/database-migrations.md) when the design requires schema evolution.

## Workflow

1. Confirm scope, acceptance criteria, constraints, and approval evidence. Identify the decisions the requirements leave open and who owns them.
2. Trace relevant existing entry points, components, dependencies, contracts, and reusable behavior. Cite source files and ADRs. Record supported consumers and compatibility constraints.
3. Define proposed system boundaries, component responsibilities, interfaces, dependency direction, and data ownership. Identify which components share an invariant and which can evolve independently.
4. Compare viable alternatives, including retaining or extending the existing design where feasible. Compare scalability, reliability, security, maintainability, cost, and operational complexity against project constraints. Recommend the simplest option that satisfies requirements and supported failure cases.
5. Evaluate repository, service layer, dependency injection, and composition against concrete needs such as workflow coordination, persistence isolation, and meaningful reuse. Compare sequential or batched handling with relevant concurrency patterns. For any concurrent design, specify ownership, limits, cancellation, and failure policy. Justify any new layer, service, or infrastructure, including microservices and clean architecture.
6. Trace data and control flows through entry points, components, stores, and integrations. For each boundary, specify logical data, inputs and outputs, errors, relevant authorization, ownership, side effects, and compatibility. Describe failure scenarios and the required behavior during retries, partial failure, and recovery where applicable.
7. Capture significant decisions as ADR candidates with the problem, requirement references, simplest viable alternative, rationale, trade-offs, and verification plan. Return the design and unresolved decisions for human approval.

## Required Output

- Architecture overview and component responsibilities, including dependencies and ownership.
- Data and control flows, including failure behavior.
- Proposed integration contracts and logical data contracts.
- Alternatives, trade-offs, design pattern rationale, and ADR candidates.
- Traceability from requirement and acceptance criterion to design decision and proposed verification.
- Risks, unresolved decisions, and approval status with evidence for any claimed approval.

## Validation and Evidence

Walk through representative success and failure paths against the acceptance criteria and supported contracts. Cite observed behavior and distinguish it from assumptions and proposed behavior. Report any checks performed and their results. Mark load, reliability, or integration expectations that still require measurement or testing.

## Constraints and Stop Conditions

Pause affected design decisions when requirements or approval evidence are missing, a material business rule is unresolved, or applicable standards conflict. Report what is blocked and who can resolve it. Leave physical schema and migration design to the Database Engineer. End the assignment with a design for human review. Application implementation and file changes beyond any explicitly assigned design artifacts are out of scope.
