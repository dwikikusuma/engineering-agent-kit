---
name: frontend-quality-gate
description: Verify scoped frontend design compliance, interaction behavior, accessibility, and responsive evidence before review and release.
---

# Frontend Quality Gate

## Activation and required inputs

Use for implementation evidence and assigned frontend review. Confirm the
revision, approved UX and project `DESIGN.md` or approved references for
the scope, required coverage, supported browsers, safe test environment,
and approved test data. Apply
[Frontend Engineering](../../../standards/frontend-engineering.md),
[Design System Standards](../../../standards/design-system.md), and
[Testing Standards](../../../standards/testing.md).

Frontend collects implementation evidence. The UI Visual Reviewer uses
[Visual Review](../visual-review/SKILL.md) for independent visual assessment.
QA owns independent functional and integration validation. The Security
Reviewer retains independent security ownership. Keep each result scoped
to the person, method, and evidence that support it.

## Checks

| Area | Evidence |
| --- | --- |
| Design compliance | Compare the approved reference and implementation for layout, hierarchy, typography, spacing, tokens, component variants, and any approved deviations. |
| Reuse and architecture | Inspect changed component contracts, state ownership, styling and data boundaries, and rationale for new or duplicated components. |
| Responsive behavior | Inspect supported narrow, intermediate, and wide views and affected breakpoint boundaries. Check content growth, zoom or reflow, overflow, and available actions. |
| Accessibility | Execute relevant automated checks and manually verify keyboard operation, focus, names and labels, announcements, contrast, reduced motion, and applicable assistive technology scenarios. Record the method and observed outcome for each. |
| Functional component tests | Exercise public interactions, state transitions, error and recovery behavior, and changed API boundaries at the appropriate test level. |
| UI state coverage | Verify applicable loading, empty, error, success, and permission states. Record the scenario or fixture and the expected and observed behavior. |
| Browser and screenshots | Record routes, steps, browser and version, viewport, zoom, theme, state, build revision, and sanitized captures or interaction logs as applicable. Screenshots support visible observations. Interactive and measured checks require their own evidence. |
| Visual regression | For appropriate stable views, compare against an approved baseline using comparable fixtures, dimensions, and runtime conditions. Review diffs and trace intentional changes to approval. |
| Anti-slop Delivery Gate | When active, verify that the implementer executed the pinned upstream gate and supplied an evidence-backed full or scoped report. The implementer owns execution. For inactive use, record the skip, absence, or integrity reason. |

## Status and remediation

Record a status for each scoped check and the aggregate for the assigned
required checks.

| Status | Meaning |
| --- | --- |
| `PASS` | The check ran, met its expected result, and has supporting evidence. |
| `FAIL` | The check ran and a required expected result was unmet. |
| `BLOCKED` | A missing prerequisite, approval, independent owner, or usable evidence prevents a result. |
| `NOT_RUN` | The check was unattempted or inapplicable. Record why and whether it is required. |

A failed required check yields `FAIL`. Otherwise use `BLOCKED` when a
required result is blocked, `NOT_RUN` when required checks remain
unattempted or none apply, and `PASS` when all required checks have
passing evidence. Optional gaps remain visible with their reasons.
Never report a visual or accessibility pass without evidence for that check.

Report the scope, revision, references, statuses, commands and actual
outcomes, and evidence locations. For each finding, include a stable ID,
severity, expected and actual behavior, reproduction steps, user impact,
and the owner and targeted remedy. Route implementation fixes to Frontend,
material design decisions to the UI/UX Designer and human, and validation
gaps to the responsible reviewer. Recheck remediated items against the
updated revision and preserve prior outcomes.

The status describes the assigned checks. Independent visual and functional
reviews retain their own verdicts. Record the human approval decision and
source separately. Final design and release approval remain with the human.
