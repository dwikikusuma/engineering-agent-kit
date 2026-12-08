# Orchestration Workflows

Each graph shows prerequisite edges. Record actual scope and approvals with
the [task template](../templates/TASK.md.template) and apply the
[Orchestration Standard](../standards/agent-orchestration.md). Assign only
the specialists whose work the change requires. A labeled arrow shows a
conditional prerequisite. Resolve its trigger before proceeding with
dependent work. Use `NOT_APPLICABLE` to omit a branch only after the
authorized decision owner records why its trigger is false, with evidence
for the relevant scope and revision. An `UNRESOLVED` trigger holds the
dependent work. Every join waits for all applicable mandatory inputs for
the same target version.

## New feature — Save a draft checkout

The feature lets a signed-in user resume an incomplete checkout.

```mermaid
flowchart TD
    requirements["Product Analyst requirements"] --> requirements_approval["Human requirements approval"]
    requirements_approval --> architecture["Architect design"]
    architecture --> architecture_approval["Human architecture and API contract approval"]
    architecture_approval -->|schema change| schema["Database Engineer schema design"]
    schema -->|schema change| schema_approval["Human schema approval"]
    architecture_approval -->|migration required| migration["Database Engineer migration artifact"]
    schema_approval -->|schema change| migration
    architecture_approval --> backend["Backend implementation"]
    migration -->|migration required| backend
    architecture_approval --> ux["UI/UX design"]
    ux --> ux_approval["Human UX approval"]
    ux_approval --> frontend["Frontend implementation"]
    architecture_approval --> frontend
    backend --> candidate["Integrated candidate C1, pinned revision"]
    frontend --> candidate
    migration -->|migration required| candidate
    candidate --> qa["QA results for C1"]
    candidate --> review["Independent Code Reviewer verdict for C1"]
    candidate --> other_checks["Other applicable reviews for C1"]
    candidate -->|migration required| migration_checks["Required migration review and operational evidence for C1"]
    candidate --> release["Human release gate for C1"]
    qa --> release
    review --> release
    other_checks --> release
    migration_checks -->|migration required| release
```

| Owner | Handoff and dependency |
| --- | --- |
| Product Analyst | Acceptance criteria for save and resume behavior and any open business decisions. Human approves before affected design proceeds. |
| Architect | Application boundaries, logical draft contract and API behavior for human approval. |
| Database Engineer | Physical schema when it changes, and a versioned migration with compatibility and recovery plans when a migration is required. Obtain material schema approval before affected authoring. Route execution through the migration workflow below. |
| Backend Engineer | Service diff and contract tests. Wait for relevant approved contracts and any schema artifacts needed for persistence integration. |
| UI/UX Designer | Approved interaction and state specifications, including resume, empty and expiry states if required. |
| Frontend Engineer | UI diff and frontend evidence. Wait for approved UX and the approved API contract. Integration waits for backend output. |
| QA Engineer and Code Reviewer | Functional results and independent review verdict against the same integrated revision. Add independent visual assessment for the UI and security review where applicable. |
| Human | Release decision based on that revision and all applicable evidence, including mandatory migration review and operational evidence when relevant. |

After architecture approval, database design and UX can run together when
they share stable inputs and have disjoint ownership. Backend may overlap UX
if backend prerequisites are met. Frontend can work to the approved API
contract before the backend build is ready if writer isolation and
independence are verified. QA and code review can overlap on a pinned
revision. Schedule any other required checks within the same two-slot limit.

In this example, the human approving the architecture confirms whether
the feature changes the schema and whether it requires a migration. A
schema change triggers schema approval and a migration. A data-only
migration, such as a backfill, triggers the migration path alone. When the
approved scope confirms no migration is needed, record `NOT_APPLICABLE`
with the scope evidence and proceed with Backend and integration without a
migration artifact. When a migration is required, Backend and integration
wait for the artifact and release waits for matching independent migration
review and operational evidence. Recheck both applicability decisions
against the pinned candidate.

If a draft lifetime rule is unclear, route it through the Product Analyst
and human and block affected design. When a review returns
`CHANGES_REQUESTED`, the Lead records the C1 cycle's disposition and holds
its release gate. Implementation can already be closed once its candidate
handoff and closure checks pass. A linked remediation task consumes C1
and the findings. The replacement gets a new review cycle.

```mermaid
flowchart TD
    old_candidate["Candidate C1, retained revision"] --> rejected["Independent review requests changes to C1"]
    old_candidate --> remediation["Linked remediation by the corrective owner"]
    rejected --> remediation
    remediation --> new_candidate["Candidate C2, superseding revision"]
    new_candidate --> new_review["Fresh applicable reviews and validation for C2"]
    new_candidate --> new_release["New human release gate for C2"]
    new_review --> new_release
```

For this synthetic cycle, assume the other gate prerequisites are
satisfied. The gate compares the candidate ID and digest from its records
and from the artifact presented for approval and execution.

| Gate candidate | Required verdict | Human decision | Presented artifact | Result |
| --- | --- | --- | --- | --- |
| C2 / digest-2 | C2 / digest-2 APPROVE | C2 / digest-2 authorized | C2 / digest-2 | Eligible |
| C2 / digest-2 | C1 / digest-1 APPROVE | C2 / digest-2 authorized | C2 / digest-2 | Blocked as stale |
| C2 / digest-2 | C1 / digest-2 APPROVE | C2 / digest-2 authorized | C2 / digest-2 | Blocked on verdict candidate mismatch |
| C2 / digest-2 | C2 / digest-1 APPROVE | C2 / digest-2 authorized | C2 / digest-2 | Blocked on verdict revision mismatch |
| C2 / digest-2 | C2 / digest-2 CHANGES_REQUESTED | C2 / digest-2 authorized | C2 / digest-2 | Blocked on negative verdict |
| C2 / digest-2 | C2 / digest-2 APPROVE | C1 / digest-1 authorized | C2 / digest-2 | Blocked on approval revision mismatch |
| C2 / digest-2 | C2 / digest-2 APPROVE | C2 / digest-2 authorized | C2 / digest-3 | Blocked on artifact revision mismatch |

## Database change — Add a uniqueness constraint to saved drafts

The Database Engineer proposes the rollout from approved invariants and
logical contracts, including existing duplicate handling.

```mermaid
flowchart TD
    proposal["Database Engineer proposal and expected invariants"] --> schema_approval["Human material schema approval"]
    schema_approval --> candidate["Database Engineer candidate M1 with test and recovery plans"]
    candidate --> test_auth["Human test authorization for M1 on the isolated test database"]
    test_auth --> test_run["DevOps synthetic migration and recovery tests"]
    candidate --> test_run
    test_run --> test_evidence["Verified test and recovery evidence for M1"]
    test_evidence -->|independent QA required| qa["QA evidence for M1"]
    test_evidence -->|independent Security required| security["Independent Security evidence for M1"]
    candidate --> db_review["Independent Database Engineer verdict for M1"]
    test_evidence --> db_review
    qa -->|independent QA required| db_review
    security -->|independent Security required| db_review
    candidate --> target_auth["Separate human execution authorization for M1 on the named target"]
    test_evidence --> target_auth
    db_review --> target_auth
    target_auth --> target_run["DevOps target execution of M1"]
    target_run --> verification["Mandatory post-execution verification"]
```

The author hands off a pinned migration, duplicate-handling strategy,
lock estimates, expected invariants, and test, compatibility and recovery
plans. The test gate authorizes DevOps to run that candidate on a named
isolated test database with synthetic drafts, within the authorized
operations and recovery scope. The test gate requires the plan and test
prerequisites. The results feed independent review.

Resolve independent QA and Security applicability separately for M1.
Use the approved validation scope for QA and the security impact assessment
for Security, including any effect on authorization, grants, or tenant
isolation. Record the authorized scope decision owner for each in the task
contract. A confirmed false trigger with documented rationale and evidence
permits `NOT_APPLICABLE`. Collect every required result for M1, in parallel
within two slots if isolation permits. Assign an independent `database`
specialist who did not contribute to M1 in every case. The reviewer applies
[Migration Review](../.agents/skills/migration-review/SKILL.md) to M1
and the corresponding test, recovery and applicable independent evidence.

The target gate separately authorizes the reviewed M1 for its named
target, with the evidence, expected impact and approved recovery actions.
Test approval grants no target authority, including for a staging rollout.
Immediately before execution DevOps checks identity, review, recovery
prerequisites and authorization, then records applied versions, monitoring,
and post-execution verification of constraints, data and affected flows.

If a duplicate-handling test fails, DevOps stops, preserves the failed
evidence, and verifies any authorized reset or recovery. A same-revision
retry requires reconciled state and matching authority. If the migration
needs correction or review rejects it, the linked remediation flow
produces M2, which needs fresh test authorization, test evidence, reviews
and separate target approval. If a target stop condition is reached or
verification fails, DevOps halts, reconciles state, and verifies the
outcome of authorized recovery. Completion remains held. A forward fix
that changes the migration starts a new cycle.

## Production bug — Checkout totals use a stale discount after cart edits

```mermaid
flowchart TD
    trace["Explorer trace"] --> fix["Backend fix and regression test"]
    fix --> candidate["Pinned fix candidate B1"]
    candidate --> review["Independent Code Reviewer verdict for B1"]
    candidate --> qa["QA results for B1"]
    review --> qa
    candidate --> release["Human release gate for B1"]
    review --> release
    qa --> release
```

| Owner | Handoff and dependency |
| --- | --- |
| Codebase Explorer | Read-only trace from a sanitized report and synthetic cart fixture. Identify the recalculation path, affected code, and reproducible evidence. |
| Backend Engineer | Bounded fix and regression test. Wait for the trace and confirm the supported business behavior and existing architecture before editing. |
| Code Reviewer | Independent findings and verdict against the fix diff and identified revision. |
| QA Engineer | Execute the approved synthetic scenario and nearby regressions against the reviewed revision. Report expected versus actual totals and any gaps. |
| Human | Decide release after required reviews and QA have passed on the same revision. Production repair or deployment requires its own explicit authorization. |

Run the dependency chain sequentially. An independent read-only impact
inventory can overlap exploration if both use fixed inputs and the inventory
adds value. If the trace lacks a reproducible input, request sanitized
evidence and hold the fix. If a fix fails review or QA, return it to Backend,
preserve the first failure, and rerun required gates on the new revision.
If the work reveals a material requirement or architecture change, record
and obtain that decision before affected implementation proceeds.
