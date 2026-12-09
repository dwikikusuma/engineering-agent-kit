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

The Lead maintains the task record and records every transition with its
actor, timestamp, revision or artifact reference, and rationale. The
specialist reports progress, evidence, or blockers. Independent reviewers
record findings and scoped verdicts. The authorized human makes decisions
reserved to the human. The Lead records those decisions with their source.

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
| `DONE` | Lead verifies the accepted artifact or decision, hands off outputs, records receipt where needed, reconciles side effects, and closes the execution record. | Terminal. Create a linked follow-up if needed. |
| `CANCELLED` | Lead records who requested cancellation, why, the settled runtime state if started, retained outputs, and cleanup or recovery evidence. | Terminal. Create a linked task for authorized replacement work. |

All transitions outside the table are invalid. A decision-only gate uses
the task lifecycle and records the human decision as its output. The Lead
presents its accepted prerequisites for decision without a specialist
dispatch. A runtime completion event,
a self-review, silence, or a successful command alone cannot make a task
`APPROVED` or `DONE`. Closing a producer verifies contract fulfillment and
handoff. Independent verdicts and human authorization govern release.

### Candidate and review cycle

1. Publish a candidate record with a unique ID, producer task and authors,
   scope, source baseline, immutable revision, artifact location, and
   implementation validation references. Use a commit SHA for a committed
   candidate or the baseline and digest of a retained complete snapshot
   for an uncommitted candidate. Include added files in the snapshot. Verify
   provenance and completeness before accepting the handoff. A mutable
   branch or workspace path alone is insufficient.
2. Assign each required independent review or validation as a separate task
   that consumes the pinned candidate and its required evidence. Record the
   candidate ID and revision, scope, evidence references, reviewer identity
   and independence, and verdict. Review completion means that the verdict
   was delivered and verified. A negative verdict still completes that
   review task.
3. Create a separate release gate with blocking dependencies on the
   candidate and all applicable affirmative independent verdicts and
   validation evidence. Record explicit human approval for that candidate,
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

Before dispatch, record the runtime and installed version, evidence source
and time, and the four layers below. Use active session or executor metadata
and authorized, non-destructive checks on approved paths or synthetic
fixtures. Compare effective settings with the task's needs and recheck
when the route, session permissions, tools, identity, or workspace changes.
If observing a child requires a dispatch, use a separately scoped, benign
metadata check with trusted inputs. Verify any required child boundary
before dispatching the affected workload.

| Layer | Evidence to inspect and record where exposed |
| --- | --- |
| A. Host OS | Effective Linux UID, GID and supplementary groups (for example, `id`), workspace ownership and mode, and effective access for relevant resolved paths. Record any known host or container isolation and egress restrictions. |
| B. Parent runtime | Active sandbox or permission profile, approval policy and applicable tool-specific gates, readable/writable roots and denials, network access and egress restrictions, enabled tools and MCP connections with relevant grants, and shell environment inheritance or filtering. Configuration files show declared settings. Verify the effective layer in the active session. |
| C. Child runtime | Expected and observed inheritance of identity, filesystem, approvals, network, tools/MCP and environment for the chosen route. Record the child's effective workspace, checkout/revision, shared or isolated resources and verification evidence. Compare child evidence with the parent policy before allowing work that relies on those boundaries. |
| D. Task scope | Authorized read/write paths, checkout, environments, tools, network destinations, actions and side effects. Record ownership and any required entry approvals. A read-only assignment restricts conduct. Verify runtime enforcement separately when the task requires containment. |

Review credential exposure through redacted policy and metadata, including
environment-variable presence or inheritance, mounted credentials or agent
sockets, and connector grants where exposed. Keep variable values,
credential stores, token-bearing endpoints, and secrets out of inspection
and the record. A shell sandbox controls shell operations. Inspect MCP
and other tool boundaries independently.

Codex documents native subagent inheritance of parent sandbox and approval
settings. Custom agent TOML selects role instructions and supported
settings without a separate permission sandbox. Check checkout visibility
and writer isolation separately from filesystem and credential containment.
Repository instructions and task scopes govern conduct. OS and runtime
controls enforce access. Check the installed CLI version and supported
options against the official documentation before proposing any runtime
configuration change. See [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents),
[permissions](https://learn.chatgpt.com/docs/permissions), and the
[configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference).

Mark each missing effective boundary `UNVERIFIED` and record the blocked
scope, responsible owner, and evidence required to resume. Block affected
sensitive, untrusted, or privileged work when a required boundary is
unverified or insufficient. Configuration inspection and role metadata
alone leave actual child execution and effective boundary checks
`UNVERIFIED`. Continue only independent work whose safety does not rely on
the missing boundary.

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
Missing executed telemetry holds acceptance criteria that require it.
Ordinary synthetic development may proceed with independently verified
registered profile selection, supported settings and effective controls.
ORCH-07 retains its executed telemetry criterion and existing disposition.

## Failure and retries

| Condition | Lead action |
| --- | --- |
| Transient execution failure | Preserve the first error. Retry at most once per unchanged task contract, within its time and resource budget, only when safe to repeat. Use runtime retry guidance and backoff where applicable. Reconcile prior run state and effects first. |
| Deterministic failure or missing input | Block the affected task with the evidence, owner, and resume condition. Retry only after a verified input, configuration, or other material change addresses the cause. |
| Specialist unavailable | Record the missing capability or availability evidence. Escalate without silently changing specialist, provider, or model. |
| Invalid handoff | Reject it with specific gaps. If review is possible, request changes. If a required input is inaccessible or absent, block the affected task. Keep downstream work gated. |
| Conflicting changes | Stop admission. If already running, stop affected writes and preserve both outputs. Inspect the base, changes, and ownership, then reconcile before redispatch. Escalate conflicts in scope or contracts to their decision owner. |
| Validation failure | Preserve the failed command, outcome, and revision. Route an actionable defect for changes or block if validation cannot proceed. Recheck the affected scope on a corrected revision. |
| Repeated failure or unresolved uncertainty | Stop automatic attempts and escalate with attempted actions, partial effects, remaining risks, and the decision needed to resume. |

Record attempt IDs, timestamps, outcomes, and any cleanup. Keep a failed
branch from fan-in and release until its required evidence is accepted.
Operational or side-effecting work follows its own approval, recovery, and
retry constraints.

## Human approval gates

Record the authorized human, decision, date, scope, applicable revision and
environment, and source reference. Missing or stale approval blocks the
action that needs it. A reviewer verdict, the ability to run a tool, and a
runtime permission prompt do not confer business or release authorization.

The human may make the decisions for ordinary synthetic development
together through the scope below. The following gates apply directly
where that approval does not cover the decision.

| Gate | When required |
| --- | --- |
| Business requirements | Before the affected design or implementation relies on the requirements. |
| Material architecture | Before implementation of affected boundaries or contracts. |
| UX and design | Before implementation of affected UX or design, with the UI/UX Designer's sign-off where applicable. |
| Material schema and migrations | Approve material schema decisions before implementation. Authorize non-production migration tests explicitly before DevOps runs them. Separately authorize target execution after reviewing the same-candidate evidence, independent verdicts, and recovery plan. Follow the [migration standard](database-migrations.md). |
| Security exceptions | Before relying on an exception, with scope and residual risk recorded. Preserve required independent security review. |
| Production data changes | Before any affected production data action. |
| Commits, pushes, merges, deployment and release | Apply the [global commit and release policy](../AGENTS.md#commit-and-release-authority). The release gate waits for all mandatory evidence for the candidate revision. |

### Approved synthetic development scope

Before dispatching engineering work under this scope, pin one project
decision record with the requirements and input revisions, named
disposable checkout and executor, parent and registered child routes,
allowed tools and actions, owned paths, synthetic data and state,
delegated design decisions, and completion and cleanup conditions. Use
the existing task record. An independent Security Reviewer verifies the
actual environment and effective controls for the allowed routes. An
independent Code Reviewer verifies scope, dependency decisions and
engineering gates. They can assess trusted evidence under existing
read-only review authority. Use a separately authorized benign preflight
if new observations are required. The human approves the reviewed record
and requirements together. Record the approval source, actor, date and
scope revision. Review and approval may cover multiple named routes and
tasks.

Use the [runtime preflight](#effective-runtime-permission-preflight). Verify
the required workspace sandbox and the effective parent and child controls
for the approved routes. Apply the [conditional prerequisite rules](#dependencies-and-scheduling)
to filesystem and write ownership, subprocess and environment inheritance,
network, approval and tool authority. Assess reachable authority, including
unused routes, wherever it can affect the approved work, expose credentials,
or cause effects outside the approved scope.
Use supported evidence of absence or effective isolation for excluded
authority, including route-correlated server-side non-dispatch or effective
isolation where transport denial is required. Reuse evidence that still
matches the actual boundary. Mark gaps `UNVERIFIED` and hold work that
depends on them. A task instruction, tool inventory or Git worktree alone
cannot establish enforcement. Serialize writers when separate writable
roots are unavailable. Full runtime security acceptance is a separate
decision.

The Lead references the scope approval in each task contract. Named
specialists may design, implement, test, independently review, remediate,
document and hand off within it. A human may explicitly delegate bounded,
reversible architecture, UX and physical-schema choices that leave
business requirements, trust boundaries and approved authority intact.
For those choices this record satisfies the kit's human design approval
requirements, including those referenced by profiles, skills, templates
and examples. Record the responsible specialist, decision and evidence.
Specialist ownership, applicable design and anti-slop standards and
UI/UX Designer sign-off still apply.

Before dispatch or execution, the Lead verifies the pinned inputs or
candidate, scope, route and effective controls. Before executing a
candidate or its tests, confirm that they resolve to the verified
snapshot and prevent concurrent mutation through execution. Continued
project approval covers routine work on a superseding revision within
the same scope. Pin each candidate. Acceptance requires independent
Code Review and QA on the same candidate, including fresh verdicts and
results for a superseding revision, with any other applicable
independent reviews.
Keep rejected evidence and use the existing retry and remediation limits.
Handoff of a validated local artifact may close the engineering task.
Commit and release gates require separate revision-specific authority.

Stop the affected task when a required control cannot be verified or
when requirements, authority, actions or boundaries exceed the approved
scope. Recheck any changed inputs, routes, grants or environment and
require renewed review and human authorization for an expanded or
invalidated scope. Use existing separate human gates for protected
governance writes, privileged, sensitive, destructive or external actions,
migration execution including tests, commit, push, merge, deployment and
release. Existing prohibitions and refusals remain in force. The project
scope permits trusted synthetic inputs and local engineering artifacts.

For PE-308C.4 and the serial writer exercise in PE-308C.5, the Lead may
enroll ordinary tasks under this section after human approval of the actual
project scope under Practical Workflow Simplification R2, approved in
`a6b2e3bb916046f14e44b2c900697b2badc94817`. For enrolled tasks this replaces
GOV-R2's per-stage and per-candidate human admission and repeat environment
review when the current approved scope and evidence still apply. The
project record also satisfies the checkout brief and addendum's ordinary
design and authoring approval requirements when explicitly covered.
Retain the pinned checkout requirements, applicable candidate-specific
Compose and migration authorization, D01 gates, parallel writer and retry
criteria, historical security and telemetry evidence, and separate
capstone decision.
[Current evaluation status](../docs/pe-308c-readiness.md#current-readiness) · [Historical GOV-R2](../docs/pe-308c-governance-proposal.md)

## Handoffs and audit record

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
