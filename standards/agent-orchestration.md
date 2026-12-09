# Agent Orchestration

## Lead and execution model

The parent Codex/T3 session is the Lead Agent. It clarifies the objective,
records missing inputs and approval gates, decomposes work, selects registered
specialists, and schedules their dependencies. It verifies outputs, resolves
coordination problems, escalates decisions to the human, maintains the task
record, and reports the result. Attribute specialist work to its actual
author and distinguish the Lead's verification from delegated execution.

The Lead uses the runtime's native tools and the repository's registered
[specialist profiles](../.codex/agents). Specialist ownership and review
independence follow [AGENTS.md](../AGENTS.md). Delegated specialists return
results to the parent. Keep delegation at one level. The parent session
provides the Lead role without a separate profile or orchestration service.

## Task contract

Use the [task template](../templates/TASK.md.template) for each delegation.
Identify the task ID, title, objective, assigned registered specialist,
requested model and reasoning, required inputs with revisions, expected
outputs, scope, explicit non-goals, and observable acceptance criteria.
List dependencies and their acceptance conditions, file ownership, explicit
read/write permissions and workspace, required skills and standards,
validation requirements, and approval requirements. Record any missing
field or prerequisite in the task record before dispatch. Use `none` or
`not applicable` with a reason when a field does not apply.

Classify risk with a rationale and the required controls. Use `low` for
bounded read-only work or isolated fixtures, `moderate` for reversible
changes to behavior or contracts, and `high` for material data, security,
cross-system, or production effects. Raise the classification when impact or
recovery uncertainty warrants closer review. Risk classification grants no
permission.

## Task lifecycle

Use the task record to track status, ownership, decisions, results and
blockers. Independent reviewers record findings and scoped verdicts.
Record the source of human approvals and the revision or artifact for
decisions that depend on it.

| State | Entry conditions and evidence | Valid exits and authority |
| --- | --- | --- |
| `DRAFT` | Lead records an objective and an initial contract. Inputs or decisions may be open. | Lead moves to `READY` after preflight, `BLOCKED` on an identified prerequisite gap, or `CANCELLED` on a cancellation decision. |
| `READY` | Lead verifies a complete contract, accepted blocking inputs, prior approvals, specialist availability where dispatch is needed, and a conflict-free ownership plan. | Lead moves to `IN_PROGRESS` after successful dispatch with a runtime ID, to `IN_REVIEW` when presenting a decision-only gate to the human, to `BLOCKED` on a newly unavailable prerequisite, or to `CANCELLED`. |
| `IN_PROGRESS` | Lead records dispatch, assigned runtime identity, and workspace. | Lead moves to `SUBMITTED` when a settled implementation run publishes a verified candidate, to `IN_REVIEW` for other outputs requiring an acceptance check or decision, to `BLOCKED` on unresolved execution or validation failure, or to `CANCELLED` after settling the run. |
| `SUBMITTED` | The implementation task delivered its pinned candidate and required implementation evidence. Downstream tasks can consume the verified submission. | Lead moves the producer to `DONE` after verifying its own acceptance criteria and closing the handoff, to `BLOCKED` if submission evidence is invalidated before closure, or to `CANCELLED` on cancellation. Record custody and cleanup. A withdrawn candidate blocks dependent gates. |
| `BLOCKED` | Lead records the missing condition, owner, evidence, and resume condition. Reconcile any partial output or live work. | Lead moves to `READY` after execution prerequisites are restored and rechecked, to `SUBMITTED` or `IN_REVIEW` when only evidence or decision access was blocked and the underlying output is unchanged, or to `CANCELLED`. |
| `IN_REVIEW` | Lead submits the task's identifiable output and validation evidence to its reviewer or decision owner for acceptance. | Lead records `CHANGES_REQUESTED` if that output needs correction, `BLOCKED` if required input or decision cannot be obtained, `APPROVED` when the contract's required decisions are recorded, or `CANCELLED`. |
| `CHANGES_REQUESTED` | Lead records findings, revision, corrective owner, and required rechecks. For a rejected candidate, record this disposition on its review cycle and block its release gate. | Lead creates a linked remediation task with its own prerequisites and retains the rejected cycle. For other task outputs, Lead may return to `READY` with a scoped revision and refreshed prerequisites, move to `BLOCKED` if corrections lack prerequisites, or to `CANCELLED`. |
| `APPROVED` | Lead records the acceptance criteria and applicable decisions for this task's own output. For a review task, an accepted verdict record may contain `CHANGES_REQUESTED`. For a release gate, record the matching affirmative verdicts and explicit human authorization. | Lead moves to `DONE` after closure checks, back to `IN_REVIEW` if relevant evidence or approval is invalidated before closure, or to `CANCELLED` if withdrawn. |
| `DONE` | Lead verifies the accepted artifact or decision, hands off outputs, reconciles side effects, and closes the task. | Terminal. Create a linked follow-up if needed. |
| `CANCELLED` | Lead records who requested cancellation, why, the settled runtime state if started, retained outputs, and cleanup or recovery evidence. | Terminal. Create a linked task for authorized replacement work. |

All transitions outside the table are invalid. A decision-only gate uses
the task lifecycle and records the human decision as its output. The Lead
presents its accepted prerequisites for decision without a specialist
dispatch. A runtime completion event,
a self-review, silence, or a successful command alone cannot make a task
`APPROVED` or `DONE`. Closing a producer verifies contract fulfillment and
handoff. Independent verdicts and human authorization govern release.

### Candidate and review cycle

1. Identify the candidate, producer, scope, files and implementation
   checks in the task output. Use a Git commit, tree or base revision with
   a complete diff that includes added files for uncommitted work. Identify
   the exact version used by review and tests and verify it at handoff.
   Keep the candidate stable while it is reviewed or tested.
2. Assign each required independent review or validation as a separate task
   that consumes the pinned candidate and its required evidence. Record the
   candidate ID and revision, scope, evidence references, reviewer identity
   and independence, and verdict. Review completion means that the verdict
   was delivered and verified. A negative verdict still completes that
   review task.
3. Keep release separate from local candidate acceptance. Require all
   applicable affirmative independent verdicts and validation on the
   candidate. Record explicit human approval for that candidate,
   revision, action, and destination or environment. At decision time and
   immediately before the authorized action, verify that the candidate is
   current, the reviewed and approved identity and revision match the
   actual artifact, and required evidence and decisions remain valid. Reject
   stale, superseded, revoked, or mismatched inputs and block the action.
   Execute against the pinned artifact or an execution target that guarantees
   the verified revision cannot change between the check and use.
4. On `CHANGES_REQUESTED`, preserve the candidate, findings, and verdicts,
   and block its release gate. Create a new remediation task linked to the
   rejected candidate and findings. Publish a superseding pinned candidate
   and start fresh required reviews, validation, and a new release gate.
   Keep the original producer and its history closed. An eligible transient
   review attempt can be retried within its budget against the same pinned
   candidate when the review remains undecided.

## Dependencies and scheduling

Maintain a directed acyclic graph with task IDs as nodes and prerequisite
outputs or approvals as edges. Reject cycles, unresolved references, and
edges without clear acceptance conditions before scheduling. A blocking
edge names the required accepted artifact, its revision or identity, and any
gate. A review consumes the candidate submission. Its verdict is a
prerequisite of the release gate. Remediation adds new downstream nodes
with new task IDs.

For each conditional prerequisite, name its trigger and the decision owner
authorized by the task contract and governing policy. Record the decision,
rationale, evidence, and scope against the pinned input or candidate
revision. Use these applicability states.

| State | Effect on dependent work |
| --- | --- |
| `APPLICABLE` | The trigger is met. Wait for the required artifact, verdict, or approval and verify its acceptance conditions. |
| `NOT_APPLICABLE` | The authorized decision owner has documented evidence and rationale that the trigger is false for this scope and revision. Omit the conditional prerequisite from fan-in. |
| `UNRESOLVED` | Applicability is unknown, disputed, or lacks a current, authorized decision with supporting evidence. Hold the dependent work until resolved. |

An absent or stale artifact for an applicable dependency leaves it
unsatisfied. Use `NOT_APPLICABLE` only for a false trigger. Required QA,
Security, independent database migration review, and human approvals remain
mandatory wherever the governing policy requires them. Recheck
applicability against the pinned candidate if the original decision used an
earlier input revision, and re-evaluate it when scope, revision, or evidence
changes. At fan-in, verify that every applicable mandatory input and every
exclusion decision is valid for the work proceeding.

Run sequentially where a task needs an earlier result. Independent tasks have
satisfied prerequisites and can execute without consuming each other's
changing outputs or contending for writable files or other mutable resources.
Architecture and UX explorations can share approved requirements with
disjoint ownership when neither needs the other's decisions. Frontend work
waits for approved UX and relevant API contracts.

Fan-out starts eligible independent tasks within the resource budget. Fan-in
waits for every mandatory branch's accepted result, for an identifiable
implementation revision where relevant. Record failed or inapplicable
branches. A failed mandatory branch blocks its dependents. Independent work
may continue when safe. Prioritize the longest chain of required work and
approval waits when choosing among ready tasks. DevOps executes migration
tests under scoped non-production authorization. Target migration execution
waits for same-candidate evidence, independent review, and separate human
approval. See the [migration sequence](database-migrations.md).

## Effective runtime permission preflight

Use the approved workspace and registered route with their existing sandbox
and approval controls in effect. Confirm the workspace, role selection and
applicable permission inheritance from the active session and reliable
existing evidence. Recheck the controls the task relies on when the workspace,
route or permissions change. Repository instructions and task scope govern
conduct. The OS and runtime enforce access. Check connector and other tool
grants separately from shell permissions when they affect the work.

Keep the VPS account non-root and preserve account isolation, resource limits,
credential protection and restrictions on unrelated projects, host resources
and production access. Keep credentials out of inspection and evidence. Use
redacted metadata when checking a credential boundary.

Record a missing relevant control as `UNVERIFIED`. Hold the specific action
when a concrete unresolved security risk or a missing or insufficient
required control affects it. Record the risk, affected action, owner and
condition to resume. Continue independent work whose safety does not rely
on that boundary. Use scoped hardening or verification when a workload or
deployment risk calls for it. Routine trusted work can use existing evidence
and active settings without a separate runtime admission review.

## Runtime and concurrency

Respect `[agents] max_threads = 2` in the
[project configuration](../.codex/config.toml). Admit at most two active
subagents across runtime routes and use fewer when slots, resources, or
evidence of independence are limited. Count starting, running, and waiting
children until terminal status and cleanup are confirmed. Keep undispatched
work in the task graph. Favor sequential execution when it delivers the
same outcome or the runtime cannot run an independent pair.

- Inspect the available spawn, wait, lifecycle, and handoff tools and the
  active environment before dispatch. In Codex/T3, a native typed spawn
  (`spawn_agent`) can select a named specialist when the tool exposes that
  profile. Match it to the repository definition and verify fixed options
  where exposed. T3 `delegate_task` exposes broad role labels and model
  options. A broad role or pasted profile text does not establish custom
  profile identity. Use a route only when it can select the required
  registered profile and supports the requested settings.
- Give each specialist the full task contract, stable input references, and
  the minimum context it needs. Verify artifact visibility and checkout
  identity, including whether uncommitted changes are visible. Use separate
  branches or worktrees for parallel writing work only where the repository
  and runtime support verified isolation. If isolation cannot be established,
  serialize writers. For shared read-only work, pin the inputs. Check
  normalized write paths, including overlapping directories, generated
  outputs, and aliases. Never admit simultaneous writers to the same files,
  including across isolated checkouts.
- Capture runtime IDs and observe progress through supported status and wait
  facilities. For native agents, wait for terminal results and check child
  status when needed. For T3 delegation, use the continuation returned by the
  tool and consume its settled result. A timeout, first reply, outstanding
  question, or pending approval does not release a slot. Collect outputs and
  close completed agents before starting more, using close when exposed or
  verifying terminal settlement when there is no close operation. For
  cancelled work, use the runtime's stop operation and confirm it has stopped
  before releasing ownership.
- Never use a generic agent to fill a specialist slot. If the required
  specialist is unavailable, block its task and continue independent work.
  Use sequential scheduling for unavailable parallel capacity when the same
  specialist and approvals remain available.

## Model routing

Resolve the per-specialist model and reasoning from
[Model Allocation Policy](model-allocation.md) and the registered profile.
Check availability in the active environment and account using the runtime's
catalog and profile metadata where exposed. Request Standard speed in
Learning Mode where selectable. If an allocation is unavailable or the
profile and policy disagree, record the discrepancy, block the affected
dispatch, and escalate to the human. Learning Mode has no automatic model
fallback. Optional Astra usage requires explicit human approval, and
runtime support to apply it with the required specialist identity.

Record planned allocation, the runtime-requested settings, and actual
executed model, reasoning, and speed when the runtime exposes them. Profile
defaults, catalog availability, and agent self-reports are insufficient
evidence of the executed settings. Label absent telemetry as unverified.
Investigate observed mismatches before accepting affected results.
Missing executed telemetry is an observability limitation. Ordinary
engineering and capstone work can proceed with the required registered
profile, supported settings and effective controls. An evaluation explicitly
measuring routing still records missing telemetry as unverified for that
measurement.

## Failure and retries

| Condition | Lead action |
| --- | --- |
| Transient execution failure | Preserve the first error. Retry at most once per unchanged task contract, within its time and resource budget, only when safe to repeat. Use runtime retry guidance and backoff where applicable. Reconcile prior run state and effects first. |
| Deterministic failure or missing input | Block the affected task with the evidence, owner, and resume condition. Retry only after a verified input, configuration, or other material change addresses the cause. |
| Specialist unavailable | Record the missing capability or availability evidence. Escalate without silently changing specialist, provider, or model. |
| Invalid handoff | Reject it with specific gaps. If review is possible, request changes. If a required input is inaccessible or absent, block the affected task. Keep downstream work gated. |
| Conflicting changes | Pause affected scheduling. If already running, stop affected writes and preserve both outputs. Inspect the base, changes, and ownership, then reconcile before redispatch. Escalate conflicts in scope or contracts to their decision owner. |
| Validation failure | Preserve the failed command, outcome, and revision. Route an actionable defect for changes or block if validation cannot proceed. Recheck the affected scope on a corrected revision. |
| Repeated failure or unresolved uncertainty | Stop automatic attempts and escalate with attempted actions, partial effects, remaining risks, and the decision needed to resume. |

Record outcomes and any cleanup with the attempt reference where available.
Keep a failed branch from fan-in and release until its required evidence is accepted.
Operational or side-effecting work follows its own approval, recovery, and
retry constraints.

## Project approval

Record one human project decision with its source, agreed requirements,
development workspace and scope, authorized tools and actions, and any
delegated design decisions. The Lead uses it to decompose and schedule
tasks, dispatch registered specialists, and coordinate in-scope design,
implementation, independent review, applicable application security review,
QA, tests, bounded remediation, retesting, documentation and local handoff.
Reference the same approval when the revision or task changes within scope.

The human can delegate bounded architecture, UX and physical schema choices
that preserve agreed requirements, trust boundaries and authorized access.
The project approval satisfies the human design approval referenced in
profiles, skills, templates and examples for those choices. Record each
decision and its owner. Complete the relevant designs and contracts before
implementing against them. Specialist ownership, applicable engineering and
design standards and UI/UX Designer sign-off still apply.

Acceptance of the final implementation requires independent Code Review,
applicable QA and other required reviews and validation against the same
candidate. Check the reviewed and tested revision again when accepting the
handoff. Rerun affected checks and obtain fresh required verdicts for a
superseding candidate using the same project approval. Keep failed results
with their original revisions. Use representative synthetic fixtures for
regressions, including stale or mismatched approvals.

Hold work outside the approved scope. Obtain separate explicit human
authorization for material scope changes, privileged, destructive, sensitive,
external and production actions, and security exceptions. Preserve independent
application security review where applicable. Migration execution, including
validation runs that apply, reverse or backfill a migration, follows the
[migration standard](database-migrations.md). Commits, pushes, merges,
deployments and release follow [commit and release authority](../AGENTS.md#commit-and-release-authority)
and the [candidate and review cycle](#candidate-and-review-cycle). Tool access
and runtime prompts do not confer business or release authorization.

## Handoffs and task record

Use the [handoff skill](../.agents/skills/agent-handoff/SKILL.md). Preserve
the task and parent IDs where exposed, assigned specialist and actual agent
ID, workspace and revision, inputs and references, output artifacts, changed
files, decisions, validation commands and actual results, open risks,
approval status and evidence, and next action. Record model and reasoning
evidence as specified above. Capture the recipient's verification or
rejection and reason. Retain superseded results when a task is revised.

Keep this record in the session or an agreed project artifact. Summarize
accepted work, blocked scope, relevant decisions, and attribution in the
delivery report. See the [workflow examples](../examples/orchestration-workflows.md).
