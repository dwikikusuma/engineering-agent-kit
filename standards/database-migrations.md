# Database Migrations

## 1. Author and plan

- Keep migrations in version control with the application or schema project. Identify the owner of each affected schema and use the project's deterministic ordering and descriptive naming convention. Preserve applied migration history and use a follow-up migration to correct an applied change.
- The Database Engineer owns physical schema and migration design and coordinates with the Architect on logical data contracts and the Backend Engineer on application compatibility and persistence integration.
- Identify application versions and other database consumers that may coexist during rollout or recovery. Verify the supported combinations at each step. Use expand-contract when deployments overlap or a direct change would break consumers. Introduce compatible structures, migrate and validate data, switch consumers, then remove obsolete structures after their dependencies and the supported recovery window have cleared.
- Plan data backfills with explicit transformations and validation. For large or interruptible work, use bounded, observable, resumable batches. Define retry behavior, progress tracking, and how concurrent writes are reconciled. Validate counts, invariants, and representative records before relying on the new data.
- Assess expected duration, lock type and duration, table rewrites, storage growth, replication lag, and impact on live workloads as applicable. Document sequencing, monitoring, stop conditions, and how execution will resume or recover after interruption.

## 2. Verify and review

- Test locally and in integration against supported database versions and representative existing schemas and data. Test the upgrade path and the supported application/schema combinations. Exercise backfill restart, failure recovery, and rollback where the plan relies on it.
- Record a recovery plan before execution. Identify reversible steps and the point beyond which reversing would lose data or break compatibility. Prefer a safe forward repair when reversal would be destructive or unsafe. Account for writes made since the migration when considering restore.
- Verify a usable backup or point-in-time recovery capability before production execution, with restore evidence appropriate to the change. Record the recovery point, responsible operator, and recovery time and data-loss expectations against the project's recovery requirements.
- Obtain independent review of the migration and its validation, operational, and recovery plans. Migration authors must not be the sole reviewers of their changes. The Security Reviewer independently reviews authorization, grants, and tenant isolation where affected.

## 3. Approve, execute, and verify

- Obtain explicit human approval before production execution, including execution through automation. Present the reviewed migration, test evidence, operational impact, and recovery plan for that decision.
- The DevOps Engineer owns approved execution and operational procedures. Run the approved migration through the designated mechanism and prevent unintended concurrent execution. Monitor progress, locking, errors, and service impact against the documented stop conditions.
- Verify the applied schema, data invariants, and affected application flows. Record migration versions, evidence, and any deviations. Keep completion and cleanup steps independently verifiable, including delayed contract changes.

Apply the [Database Standards](database.md) to the resulting schema and the [Concurrency Patterns](concurrency-patterns.md) to concurrent backfills or workers.
