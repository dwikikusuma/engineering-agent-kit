---
name: migration-review
description: Independently review proposed database migrations and their validation, rollout, and recovery evidence without executing migrations or modifying files.
---

# Migration Review

## Objective

Determine whether a versioned migration and its execution and recovery plans meet integrity, compatibility, and operational requirements.

## Activation and Required Inputs

Use when assigned an independent, read-only review of a database migration or backfill. Gather the migration diff and author, current schema and version history, supported database and application versions, approved invariants, rollout and recovery plans, and existing test evidence.

Read [Database Migrations](../../../standards/database-migrations.md), [Database Standards](../../../standards/database.md), and [Engineering Principles](../../../standards/engineering-principles.md). Use [Concurrency Patterns](../../../standards/concurrency-patterns.md) for concurrent backfills or workers.

## Workflow

1. Record the revision, files, author, and whether you are independent. If you authored any reviewed migration or independence cannot be established, flag the independent review as outstanding.
2. Check deterministic ordering, version control, schema ownership, and preservation of applied history. Trace the upgrade from representative existing states and check which old and new application versions and other consumers can run at each rollout and recovery step.
3. Inspect primary and foreign keys, referential actions, nullability, uniqueness, checks, and index changes against approved invariants and existing data. Identify destructive steps, irreversible transformations, and possible data loss. Verify expand-contract sequencing when required, including removal only after consumers and the supported recovery window have cleared.
4. Evaluate expected duration, locks, table rewrites, storage, replication lag, and workload impact where applicable. Check backfill transformations, bounded resource use, resumability, retry behavior, handling of concurrent writes, and validation of counts, invariants, and representative records. Check monitoring, stop conditions, and safeguards against concurrent execution.
5. Identify the feasible rollback or forward repair at each step and the point at which reversal becomes unsafe. Review backup or point-in-time recovery prerequisites, restore evidence, ownership, recovery time, and treatment of writes since the recovery point.
6. Check roles, grants, RLS coverage and bypass paths, and isolation regressions. Verify that affected authorization, grants, and tenant isolation have independent security review.
7. Inspect existing migration and integration results for supported engines, representative data, upgrades, application/schema compatibility, and applicable backfill restart and recovery tests. Link evidence to the reviewed revision and flag missing or stale coverage.

## Required Output

- Review scope and reviewer independence status.
- Findings ordered by severity with exact file and line references where available, evidence, impact or risk, and recommended remediation.
- Evidence reviewed, missing checks, and the reason any material check is inapplicable.
- `APPROVE` or `REQUEST_CHANGES`. Use `REQUEST_CHANGES` when a blocking defect, required evidence gap, or unresolved independence issue prevents approval.

## Validation and Evidence

Use static inspection and existing test, plan, and recovery artifacts. Identify their source, revision, and environment where known. Distinguish observed defects from unverified risks and record whether evidence covers the affected rollout steps.

## Constraints and Stop Conditions

Do not modify files, apply or roll back migrations, run backfills, or run tests that execute migrations. If independence or required context is missing, report the blocker and complete only the static checks supported by the evidence. The verdict is a review result. Human approval and DevOps ownership apply to execution.
