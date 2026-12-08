---
name: frontend-implementation
description: Implement approved accessible, responsive frontend changes with reusable components and evidence-backed handoff.
---

# Frontend Implementation

## Activation and required inputs

Use for assigned frontend implementation. Confirm approved requirements,
UX handoff, acceptance criteria, relevant architecture and API contracts,
supported environments, and file ownership. Read the approved project
`DESIGN.md` when available. If it is absent, record which approved UX and
component references govern the change. Route missing material decisions to
the UI/UX Designer and human through the Lead Agent and pause affected work.

Apply [Frontend Engineering](../../../standards/frontend-engineering.md)
and [Design System Standards](../../../standards/design-system.md).
Inspect current behavior, component inventory, styling and state conventions,
and available tests before making changes.

## Anti-slop activation

Installation is optional. For applicable UI implementation, run the raw
offline status command from the target project directory before loading any
Anti-slop content. Use `python3 scripts/extensions/antislop.py status` in
the kit, or invoke that script by its kit path from a separate Git project.
The installer resolves the nearest enclosing Git project. See the
[extension guide](../../../extensions/antislop/README.md).

| Status | Action |
| --- | --- |
| Exit 0 | Use only the verified installed profile and its managed files. |
| Exit 3 | Report absence and continue with internal standards. |
| Exit 1 or a check that cannot verify integrity | Report why Anti-slop activation is blocked. Leave upstream files unloaded and continue with internal standards for otherwise approved work. |

With a verified profile, apply `during` mode by default for applicable
assigned UI implementation. Honor explicit skip requests and skip unrelated
work. An explicitly requested `after` audit follows its own approved scope
and does not authorize implementation. Resolve the mode from the assignment
and kit policy. Announce the active mode and its source before editing.
Leave user preferences unread and unchanged.

Read the installed core skill at `.agents/skills/antislop/SKILL.md`, the
standalone rulebook `.agents/antislop.md`, and the relevant installed
UI (`antislop-ui`), accessibility (`antislop-human`), and responsive
(`antislop-layoutmobile`) skill files under `.agents/skills/`.
Read `antislop-copywriting` and `antislop-code` only for relevant work
when verified as part of the extended profile. Resolve design direction
and record the upstream Design Read before building. Follow the upstream
asset approval rules. Approved requirements, engineering and security
standards, and human approval gates govern application of the filter.

Never install, update, remove, or modify extensions autonomously. Use
installed text guidance and approved project tools. Leave upstream helpers,
plugin setup, and dependency installation out of the workflow.

## Workflow

1. Trace the affected routes and workflows to approved requirements and
   UX references. Define component contracts, composition boundaries,
   state ownership, and data access using current conventions.
2. Implement the approved design using existing tokens, variants, and
   components where suitable. Record material decisions and trade-offs.
3. Implement applicable loading, empty, error, success, and permission
   states. Cover transitions, recovery, pending actions, and keyboard
   and assistive technology behavior.
4. Check responsive behavior and accessibility in the affected states.
   Run applicable frontend tests and project validation commands. Use
   the [Frontend Quality Gate](../frontend-quality-gate/SKILL.md) to
   capture implementation evidence and gaps for independent review.
5. When Anti-slop is active, run its mandatory Delivery Gate yourself
   before handoff. Use the upstream full or scoped format as applicable,
   include the active skill checklists, and back each pass with actual
   evidence. Fix failures and rerun affected checks. Report missing
   evidence as a blocker and leave the delivery incomplete.

## Required output

Report changed files and workflows, reusable component and state decisions,
approved design references, covered states, extension status and active mode
or skip reason, test commands and actual outcomes, and browser and
accessibility evidence. Include deviations, limitations, blockers, and
remaining independent review or human approval.
