---
name: agent-handoff
description: Transfer versioned specialist artifacts and validation evidence to a recipient who can verify the handoff and identify blockers.
---

# Agent Handoff

## Activation and required inputs

Use when transferring work to a specialist, reviewer, or the parent.
Gather the [task contract](../../../templates/TASK.md.template), accepted
inputs, intended consumer, acceptance criteria, revision, and approval
requirements. Apply the [Orchestration Standard](../../../standards/agent-orchestration.md).

## Workflow

1. The sender identifies the task, specialist, runtime agent and parent
   IDs where available, workspace, base and output revisions, and approved
   inputs. Include actual artifact paths, message references, or content
   hashes as appropriate. When a consumer cannot see the workspace, provide
   an authorized snapshot or the needed artifact content in the brief.
2. Return output against the acceptance criteria. List created, changed,
   and removed files, or state that the task was read-only. Attach exact
   validation commands, results, evidence, and gaps. Link decisions to
   their source and record rationale, trade-offs, and decision owner.
   Record unresolved risks, blockers with resume conditions, approval
   status with evidence, and the next action.
3. The recipient opens the actual artifacts and checks provenance, revision,
   permissions, completeness, applicable approvals, and fitness for the
   downstream contract. Correlate results with the target revision and
   reproduce a focused check when necessary and authorized.
4. Record acceptance with the artifacts checked, or reject with the exact
   evidence gap, responsible owner, and recheck condition. Tell the Lead
   which downstream actions are blocked. Preserve prior records when a
   corrected or superseding handoff arrives.

## Constraints and stop conditions

Omit credentials and unauthorized data. Pause affected work on inaccessible
artifacts, incompatible revisions, or missing approval. A handoff acceptance
verifies the input for the recipient's work. Required independent review
and human approval retain their own evidence and authority.
