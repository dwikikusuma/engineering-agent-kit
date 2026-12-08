# Orchestration Workflows

Each graph shows prerequisite edges. Record actual scope and approvals with
the [task template](../templates/TASK.md.template) and apply the
[Orchestration Standard](../standards/agent-orchestration.md). Assign only
the specialists whose work the change requires. Every join requires all
applicable inputs for the same target version.

## New feature — Save a draft checkout

The feature lets a signed-in user resume an incomplete checkout.

```text
Product Analyst → Human requirements approval → Architect → Human architecture approval
  ├→ Database Engineer (if storage changes) → Human schema approval → migration artifact
  ├→ Backend Engineer ← approved API contract + schema artifacts when needed
  └→ UI/UX Designer → Human UX approval
Approved UX + approved API contract → Frontend Engineer
Backend + Frontend + applicable database artifacts → integrated revision
  → {QA Engineer, Code Reviewer, other required reviewers} → Human release approval
```

| Owner | Handoff and dependency |
| --- | --- |
| Product Analyst | Acceptance criteria for save and resume behavior and any open business decisions. Human approves before affected design proceeds. |
| Architect | Application boundaries, logical draft contract and API behavior for human approval. |
| Database Engineer | Physical schema, compatibility and recovery plan, and versioned migration if new storage is needed. Obtain material schema approval before affected authoring. Route execution through the migration workflow below. |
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

If a draft lifetime rule is unclear, route it through the Product Analyst
and human and block affected design. If review finds a contract mismatch or
QA finds a regression, route fixes to the owner. Revalidate the changed
revision and hold release.

## Database change — Add a uniqueness constraint to saved drafts

The Database Engineer proposes the rollout from approved invariants and
logical contracts, including existing duplicate handling.

```text
Database Engineer (proposal) → Human material schema approval → Database Engineer (migration)
  → Independent Database Engineer (migration reviewer)
  → {Security Reviewer if security boundaries change, QA Engineer if independent testing is required}
  → Human execution approval → DevOps Engineer → Post-execution verification
```

The author hands off a versioned migration, duplicate-resolution evidence,
lock estimates, compatibility and recovery plans, and approved synthetic
test results. Assign a separate `database` specialist instance that did not
contribute to the migration. The reviewer applies
[Migration Review](../.agents/skills/migration-review/SKILL.md) and returns
an independent verdict or blocking findings. Where required, collect security
and QA evidence in parallel within two slots, using the same revision with
compatible environment isolation. If the migration reviewer needs their
evidence before an affirmative verdict, recheck after the evidence arrives.

Human execution approval references the reviewed revision, target
environment, operational impact, and recovery evidence. DevOps owns
execution and records applied versions, monitoring, and verification of
constraints, data invariants, and affected flows. Schedule any migration
execution needed for tests with DevOps under applicable explicit approval.
Independent QA and security checks do not substitute for migration review.

If duplicates violate the planned invariant, return the migration to the
author and surface unresolved business decisions. If reviews, recovery
evidence, or approval are missing, hold execution. If a stop condition is
reached during approved execution, DevOps follows the reviewed recovery
procedure and reports the actual state.

## Production bug — Checkout totals use a stale discount after cart edits

```text
Explorer → Backend Engineer → Code Reviewer → QA Engineer → Human release approval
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
