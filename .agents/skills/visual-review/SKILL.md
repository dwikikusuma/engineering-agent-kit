---
name: visual-review
description: Independently assess implemented UI against approved UX and visual references using verified screenshots or browser inspection.
---

# Visual Review

## Activation and Required Inputs

Use for an assigned independent visual review of implemented UI. Gather the
implementation revision, approved UX specifications and design references,
required screens and states, approved viewport sizes, and available screenshots
or authorized browser access. Read the
[Testing Standards](../../../standards/testing.md) and applicable approved
project frontend standards.

## Workflow

1. Confirm reviewer independence, revision, and review scope. Map each
   required screen, state, and viewport to its approved reference.
2. Verify evidence provenance, including build or revision, screen, state, and
   viewport dimensions. Record browser, zoom, or theme where they affect the
   comparison. Use authorized browser inspection or supplied captures as
   appropriate. Mark missing or unverifiable coverage explicitly.
3. Compare visual hierarchy, typography, spacing, alignment, colors, and
   component variants with the references. Inspect reflow, clipping, overflow,
   action visibility, and legibility at approved viewport sizes. Compare
   loading, empty, error, success, and permission states where evidenced.
4. Flag generic visual patterns or unjustified decoration when they obscure
   hierarchy, add clutter, or conflict with the reference. Check visible
   accessibility cues such as focus indicators, contrast, and reliance on color
   within the limits of the evidence. Record checks requiring live interaction
   or measurement as gaps when they cannot be verified.
5. For each confirmed defect, record a stable ID, screen and component, state,
   viewport, screenshot reference, expected and observed appearance, user
   impact, severity, and recommended correction. Cite the approved reference
   and include the steps or setup needed to reproduce the view.

## Severity and Verdict

| Severity | Visual impact |
| --- | --- |
| Critical | A visual defect makes essential information or a critical action unavailable. |
| Major | A material deviation impairs legibility, navigation, or task completion in supported conditions. |
| Minor | A localized inconsistency has limited impact on using the interface. |

Report the revision, approved references, independence, reviewed coverage,
findings by severity, evidence gaps, and one verdict for the assigned scope.

- `BLOCKED` when independence, approved references, required visual evidence,
  or required browser inspection capability is unavailable. Report any
  supported findings and the evidence needed to resume.
- `REQUEST_CHANGES` when sufficient evidence confirms a defect that blocks
  approval under the visual criteria. Critical and major defects block
  approval by default.
- `APPROVE` when required coverage is evidenced and no blocking defect remains.

## Constraints and Stop Conditions

Keep review read-only. Route corrections to the Frontend Engineer and leave
functional and integration validation to QA. Claim only checks actually
performed. Screenshots alone cannot establish functional correctness or full
accessibility compliance. The verdict covers the assigned visual scope.
The human owns final design and release approval.
