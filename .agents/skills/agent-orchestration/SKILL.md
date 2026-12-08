---
name: agent-orchestration
description: Coordinate registered specialists from the parent Codex or T3 session using task contracts, dependencies, verified handoffs, and human approvals.
---

# Agent Orchestration

## Activation and required inputs

Use from the parent session when an assignment calls for specialist
delegation or independent review. Gather the objective, agreed scope,
acceptance criteria, project constraints, approval evidence, relevant
revisions, and available runtime tools.

Apply the [Orchestration Standard](../../../standards/agent-orchestration.md),
[Model Allocation Policy](../../../standards/model-allocation.md), and
[Concurrency Patterns](../../../standards/concurrency-patterns.md).

## Workflow

1. Confirm intent and identify facts, assumptions, and decisions requiring
   human approval. Continue unaffected analysis when a decision is pending.
2. Apply [Task Decomposition](../task-decomposition/SKILL.md). Choose
   suitable registered specialists, preserve review independence, and
   record the graph and approval gates in the task contracts.
3. Verify the runtime can select each required specialist and allocation.
   Resolve dependencies, ownership, permissions, isolation, and capacity
   before dispatch. Prefer sequential execution and admit at most two
   independent subagents when parallel execution has a clear benefit.
4. Pass the full contract and versioned references. Record actual runtime
   IDs, use supported waiting and lifecycle tools, and handle missing
   inputs, failed attempts, or approval requests under the standard.
5. Apply [Agent Handoff](../agent-handoff/SKILL.md) to verify and forward
   results. Check revisions, evidence, mandatory fan-in, and approval
   status before advancing dependents. Close or confirm settlement of
   finished children before starting more.
6. Reconcile the execution record against acceptance criteria. Present
   outstanding human decisions with scope, evidence, and impact. Report
   artifacts, responsible agents, observed settings and validation,
   blockers, risks, and next action.

## Constraints and stop conditions

Keep dispatch at the parent level. Block affected tasks when a required
profile, input, evidence, or approval is unavailable. Specialist
recommendations and runtime completion cannot satisfy a human gate.
