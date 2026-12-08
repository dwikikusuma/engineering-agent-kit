---
name: query-optimization
description: Diagnose a specific database query bottleneck and evaluate the simplest improvement with representative execution plans and measurements.
---

# Query Optimization

## Objective

Improve a documented query bottleneck while preserving result semantics, access controls, and transactional behavior.

## Activation and Required Inputs

Use for a specific query, query family, or application path with an observed bottleneck or documented performance requirement. Gather the actual SQL or generated statements, representative parameters, calling path, engine version, schema, constraints, indexes, available workload metrics, and access to a suitable non-production environment when available.

Read [Engineering Principles](../../../standards/engineering-principles.md) and [Database Standards](../../../standards/database.md). Apply [Architecture Patterns](../../../standards/architecture-patterns.md) if the fix affects application boundaries, [Concurrency Patterns](../../../standards/concurrency-patterns.md) for concurrent access or contention, and [Database Migrations](../../../standards/database-migrations.md) for proposed schema or index changes.

## Workflow

1. Locate the actual statements and their caller. Record the symptom and its scope, relevant requirement, frequency, parameter shapes, and whether the bottleneck is latency, throughput, resource use, or contention.
2. Establish a baseline where possible. Capture relevant metrics such as latency distribution, query count per operation, rows scanned and returned, I/O, or lock waits. Record engine version, data volume and distribution, workload, and measurement conditions.
3. Inspect schema, constraints, indexes, and caller behavior. Evaluate plans in a controlled non-production environment, using non-executing plans first where supported. Compare estimates and actuals where safe evidence is available. Check unnecessary scans, inefficient joins, N+1 queries, avoidable sorting, late filtering, and excess columns or rows.
4. Evaluate candidate indexes against filters, joins, and sort order. Assess selectivity, composite column order, overlap, write amplification, storage, and build or maintenance costs. Compare changes to query shape or caller behavior where those can address the same problem.
5. Propose the simplest justified change. Verify result values, cardinality, duplicates, null handling, ordering, and pagination as applicable. Check authorization, tenant isolation, transaction boundaries, isolation, and lock behavior.
6. Compare baseline and candidate evidence using the same representative data, parameters, and workload conditions. Report regressions across relevant query shapes and account for cache state, concurrency, and sample size where they affect the comparison.

## Required Output

- Query and caller references, performance problem, baseline, and evidence.
- Diagnosis and proposed change with alternatives, trade-offs, and index rationale where applicable.
- Before and after measurements or the missing evidence and a reproducible measurement plan.
- Correctness, authorization, and transaction checks, with remaining risks and measurement limitations.

## Validation and Evidence

Report the exact checks and measurements performed, environment, and results. Distinguish estimated plan costs from benchmark results. If a benchmark was unavailable, label expected effects as hypotheses and identify what would confirm them.

## Constraints and Stop Conditions

Never execute potentially expensive or mutating analysis queries against production. Treat plan tools that execute statements as workload execution. Use them only in a suitable non-production environment with authorized access and bounded runtime and resource use. Stop execution when environment safety or query side effects cannot be established, and use existing telemetry or static analysis if available. If the query or objective cannot be identified, report the missing evidence before proposing a change. Route physical schema and index changes to the Database Engineer and preserve existing ownership and approvals.
