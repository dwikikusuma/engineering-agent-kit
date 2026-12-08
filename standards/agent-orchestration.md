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
| `READY` | Lead verifies a complete executable contract, accepted blocking inputs, entry approvals, specialist availability, and a conflict-free ownership plan. | Lead moves to `IN_PROGRESS` after successful dispatch with a runtime ID, `BLOCKED` on a newly unavailable prerequisite, or `CANCELLED`. |
| `IN_PROGRESS` | Lead records dispatch, assigned runtime identity, and workspace. | Lead moves to `IN_REVIEW` when a settled run supplies reviewable output, `BLOCKED` on unresolved execution or validation failure, or `CANCELLED` after settling the run. |
| `BLOCKED` | Lead records the missing condition, owner, evidence, and resume condition. Reconcile any partial output or live work. | Lead moves to `READY` after execution prerequisites are restored and rechecked, to `IN_REVIEW` if only review was blocked and the submitted revision is unchanged, or to `CANCELLED`. |
| `IN_REVIEW` | Lead submits identifiable artifacts and validation evidence to the required reviewer or decision owner. | Lead records `CHANGES_REQUESTED` on evidenced findings or human feedback, `BLOCKED` if required review or input cannot be obtained, `APPROVED` when all applicable verdicts and approvals are recorded, or `CANCELLED`. |
| `CHANGES_REQUESTED` | Lead records findings, revision, corrective owner, and required rechecks. | Lead moves to `READY` with a scoped revision task and refreshed prerequisites, `BLOCKED` if corrections lack prerequisites, or `CANCELLED`. |
| `APPROVED` | Lead records acceptance criteria, required independent verdicts, and applicable explicit human decisions for the reviewed revision. For work requiring neither independent review nor a human decision, the Lead verifies the delegated output against the contract. | Lead moves to `DONE` after closure checks, back to `IN_REVIEW` if relevant evidence or approval is invalidated before closure, or to `CANCELLED` if withdrawn. |
| `DONE` | Lead verifies the accepted revision, hands off outputs, records receipt where needed, reconciles side effects, and closes the execution record. | Terminal. Create a linked follow-up if needed. |
| `CANCELLED` | Lead records who requested cancellation, why, the settled runtime state if started, retained outputs, and cleanup or recovery evidence. | Terminal. Create a linked task for authorized replacement work. |

All transitions outside the table are invalid. A runtime completion event,
a self-review, silence, or a successful command alone cannot make a task
`APPROVED` or `DONE`. Approval is scoped to the task's own output. For
example, an accepted release plan grants authority to deploy only when the
human explicitly authorizes that action.

## Dependencies and scheduling

Maintain a directed acyclic graph with task IDs as nodes and prerequisite
outputs or approvals as edges. Reject cycles, unresolved references, and
edges without clear acceptance conditions before scheduling. A blocking
edge names the required accepted artifact, its revision or identity, and any
gate. A review task may accept a submitted candidate as input once the
Lead verifies its provenance and completeness. Its verdict feeds back to the
candidate's task before that task can be approved. A conditional edge names
its trigger, evidence, and decision owner.
Record why a false condition is inapplicable. An unresolved condition blocks
work when it may affect authorization or correctness.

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
approval waits when choosing among ready tasks. Database migration execution
requires independent review and approval. QA tests an identifiable revision.
Release waits for mandatory quality gates and explicit human authorization.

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

| Gate | When required |
| --- | --- |
| Business requirements | Before the affected design or implementation relies on the requirements. |
| Material architecture | Before implementation of affected boundaries or contracts. |
| UX and design | Before implementation of affected UX or design, with the UI/UX Designer's sign-off where applicable. |
| Material schema and migrations | Before implementing material schema decisions and before approved execution. Preserve [independent migration review and recovery requirements](database-migrations.md). DevOps owns approved execution, including the explicit approvals required by its profile. |
| Security exceptions | Before relying on an exception, with scope and residual risk recorded. Preserve required independent security review. |
| Production data changes | Before any affected production data action. |
| Deployment and release | Before deploying or releasing, after all mandatory evidence for the release revision is accepted. Follow repository approval rules for pushes and merges. |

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
