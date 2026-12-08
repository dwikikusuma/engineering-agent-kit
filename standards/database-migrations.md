# Database Migrations

## 1. Author and plan

- Keep migrations in version control with the application or schema project. Identify the owner of each affected schema and use the project's deterministic ordering and descriptive naming convention. Preserve applied migration history and use a follow-up migration to correct an applied change.
- The Database Engineer owns physical schema and migration design and coordinates with the Architect on logical data contracts and the Backend Engineer on application compatibility and persistence integration.
- Identify application versions and other database consumers that may coexist during rollout or recovery. Verify the supported combinations at each step. Use expand-contract when deployments overlap or a direct change would break consumers. Introduce compatible structures, migrate and validate data, switch consumers, then remove obsolete structures after their dependencies and the supported recovery window have cleared.
- Plan data backfills with explicit transformations and validation. For large or interruptible work, use bounded, observable, resumable batches. Define retry behavior, progress tracking, and how concurrent writes are reconciled. Validate counts, invariants, and representative records before relying on the new data.
- Assess expected duration, lock type and duration, table rewrites, storage growth, replication lag, and impact on live workloads as applicable. Document sequencing, monitoring, stop conditions, and how execution will resume or recover after interruption.
- The Database Engineer defines the test strategy, expected invariants and
  outcomes, and required recovery evidence. Cover supported database and
  application/schema combinations, upgrades from representative existing
  state, and backfill restart, failure recovery, and rollback where the
  plan relies on them.
- Record a recovery plan before execution. Identify reversible steps and the point beyond which reversing would lose data or break compatibility. Prefer a safe forward repair when reversal would be destructive or unsafe. Account for writes made since the migration when considering restore.
- Publish the ordered migrations, test strategy, rollout and recovery
  plans, and required implementation evidence as one
  [immutable candidate](agent-orchestration.md#candidate-and-review-cycle).

## 2. Authorize and run non-production tests

1. Obtain explicit human test authorization before executing a migration for
   validation, including local or automated runs. The decision identifies
   the candidate revision, isolated non-production environment, allowed operations and
   data, and bounds for retries and recovery rehearsals. Base this gate
   on the test plan, impact, and initial recovery prerequisites. Final
   migration review uses the resulting evidence.
2. DevOps verifies the candidate and test scope, applies the exact migration
   through the approved mechanism, and executes in-scope recovery exercises.
   Use representative synthetic fixtures. Record candidate ID and revision,
   environment and starting state, commands, applied versions, expected and
   actual outcomes, and verification of resulting and recovered state.
3. On failed tests, interruption, or an unexpected state, stop the run,
   record the failure and partial effects, and hold downstream gates.
   DevOps reconciles state and performs only authorized reset or recovery
   steps. Verify the resulting state before any retry. Retry the same
   candidate only within explicit authorization and the task's retry
   bounds. Obtain new authorization for changed scope or a new candidate.

## 3. Collect independent evidence and review

- QA and Security provide independent evidence when applicable. QA verifies
  expected invariants, compatibility and affected flows. Security reviews
  affected authorization, grants and tenant isolation. Any check that
  applies or reverses a migration or runs a migration backfill uses DevOps
  execution under the matching authorization.
- A separate Database Engineer who did not author or contribute to the
  migration performs independent, read-only review. Review the same
  immutable candidate, its test and recovery results, operational plan, and
  applicable QA and Security evidence. Record a verdict against the
  candidate ID, revision and evidence. Evidence from QA and Security
  complements the required independent database verdict.
- Missing evidence, failed results, or `CHANGES_REQUESTED` block target
  execution. Preserve findings and link corrections to the rejected
  candidate. A changed candidate requires fresh test authorization, test
  evidence, applicable independent validation and reviews, and target
  approval. When only evidence is replaced, revalidate affected evidence
  and refresh the affected verdicts and target approval for the unchanged
  candidate before execution.

## 4. Authorize and execute in the target environment

1. Obtain separate explicit human approval for the named target environment,
   including any staging rollout and production execution. Identify the
   reviewed candidate and evidence, operation, target, window, expected
   impact, and authorized recovery actions. Test authorization is limited
   to the approved test run and grants no target or production authority.
2. Before production execution, verify a usable backup or point-in-time
   recovery capability with restore evidence appropriate to the change.
   Record the recovery point, operator, and recovery time and data-loss
   expectations against project requirements. Satisfy any recovery
   prerequisites for other targets before executing there.
3. DevOps rechecks the candidate, accepted evidence and verdicts, active
   approval, target identity and recovery prerequisites immediately before
   execution, including runs through automation. Prevent unintended
   concurrent execution. Monitor progress, locking, errors and service
   impact against the documented stop conditions.

## 5. Verify or recover

- Post-execution verification is required. DevOps records applied versions
  and verifies the resulting schema, data invariants, and affected
  application flows after each execution or recovery attempt. Record
  deviations, actual state, and any unverified checks. Close a rollout only
  after the required checks pass. Keep cleanup steps independently
  verifiable, including delayed contract changes.
- On a stop condition or failed verification, stop and hold completion.
  DevOps records the state and follows the reviewed, authorized recovery
  plan. Obtain explicit authorization for recovery actions outside that
  scope. Verify recovered state before considering a retry and recheck
  evidence and authorization. Route a forward repair that changes the
  migration through a new candidate and review cycle.

Apply the [Database Standards](database.md) to the resulting schema and the [Concurrency Patterns](concurrency-patterns.md) to concurrent backfills or workers.
