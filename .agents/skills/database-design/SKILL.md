---
name: database-design
description: Propose physical database schemas, integrity controls, and migration requirements from approved logical data contracts and business invariants.
---

# Database Design

## Objective

Translate approved data requirements into an engine-specific schema with verifiable integrity, access controls, and rollout requirements.

## Activation and Required Inputs

Use for a new physical schema or a material change to existing storage, integrity, or access controls. Gather approved requirements, architecture, logical data contracts, business invariants, and engine and version constraints. Inspect available schemas, migrations, consumers, workload evidence, and rollout and recovery requirements.

Read [Engineering Principles](../../../standards/engineering-principles.md), [Architecture Patterns](../../../standards/architecture-patterns.md), [Database Standards](../../../standards/database.md), and [Database Migrations](../../../standards/database-migrations.md). Apply [Concurrency Patterns](../../../standards/concurrency-patterns.md) to concurrent or asynchronous work.

## Workflow

1. Map approved invariants, ownership, tenancy, lifecycle, and access requirements to the existing logical model and schema. Inspect migration history and consumer expectations for compatibility constraints. Cite the source for each material decision.
2. Identify entities, relationships, and cardinality. Evaluate normalization around the source of truth. For justified denormalization, record the workload need and how derived data will be updated, reconciled, and rebuilt.
3. Specify types, precision, defaults, primary and foreign keys, nullability, uniqueness, and check constraints. Map each invariant to its enforcement point and verify engine semantics, including how nulls affect checks and uniqueness. Document referential actions on update and delete, including retention and archival effects where applicable.
4. Map indexes to query filters, joins, ordering, or integrity requirements. Explain composite order, expected selectivity, overlapping indexes, and write, storage, and build costs.
5. Define transaction boundaries around protected invariants. Identify anomalies to prevent and evaluate isolation, lock scope and order, conflict or deadlock handling, safe retries, and connection lifecycle and budgets.
6. Specify least-privilege roles and grants for runtime, migration, and administrative access. Evaluate tenant-aware keys and references, reads, writes, background jobs, privileged paths, and reused connections. Apply row-level security (RLS) where supported and required. Specify how alternative isolation controls will be verified where applicable.
7. Define migration sequencing, supported application/schema combinations, backfill and integrity checks, operational impact, and rollback or forward recovery requirements. Identify when expand-contract is needed. Coordinate with the Architect on logical contracts, the Backend Engineer on persistence compatibility, and the DevOps Engineer on execution prerequisites. Record independent migration and security review needs.

## Required Output

- Physical schema proposal with entity ownership, key and relationship decisions, cardinality, and constraint strategy.
- Index rationale mapped to query patterns or integrity requirements.
- Transaction and concurrency considerations.
- Authorization and tenant isolation strategy.
- Migration, compatibility, and recovery requirements.
- Validation plan linked to invariants and decisions, with risks and unresolved decisions.

## Validation and Evidence

Specify checks for valid and invalid data, referential actions, existing records and upgrades, supported consumer versions, and concurrent access. Include isolation tests across tenants, roles, and reused connections where applicable. Use representative query plans or benchmarks in a suitable non-production environment when available. Record actual results and evidence gaps. Treat unmeasured performance effects as hypotheses.

## Constraints and Stop Conditions

Pause affected choices when an invariant, logical contract, approval, or engine guarantee is unresolved or applicable standards conflict. Route changes to logical contracts to the Architect. Do not invent business rules or remove integrity controls to simplify application code. This procedure produces a proposal. Migration authoring requires approved scope and independent review, and approved execution belongs to the DevOps Engineer.
