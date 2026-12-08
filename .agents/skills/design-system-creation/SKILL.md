---
name: design-system-creation
description: Define product-specific tokens, reusable component specifications, and visual direction for human approval.
---

# Design System Creation

## Activation and required inputs

Use for an assigned product with approved requirements and UX direction.
Gather acceptance criteria, user and workflow evidence, visual references
approved for use, accessibility needs, and existing components and brand
constraints. The UI/UX Designer owns the design specification and signs
off before human approval. For missing product context or material
decisions, identify the decision owner and pause the affected scope.

Apply the [Design System Standards](../../../standards/design-system.md)
and relevant [Frontend Engineering](../../../standards/frontend-engineering.md)
requirements. Use the [DESIGN.md template](../../../templates/DESIGN.md.template).
For user journeys, flows, and screen specifications, apply
[UX Design](../ux-design/SKILL.md).

## Workflow

1. Inventory existing tokens, components, and usage. Map the visual
   choices the project needs to its users, tasks, and approved direction.
2. Establish design principles, hierarchy, density, and brand expression.
   Document how the principles affect real product screens and states.
3. Define semantic tokens and supported theme and state mappings. Define
   typography, spacing, layout, reflow, elevation, stacking, and motion
   rules grounded in representative content. Verify proposed contrast
   pairings with measured evidence where possible.
4. Specify required reusable components. Record anatomy, contracts,
   variants, composition, states, responsive behavior, accessibility
   expectations, and acceptance checks. Walk through key flows including
   recovery and permission states. Note evidence still needed in a browser.
5. Record decisions, rationale, trade-offs, and proposed deviations.
   Trace approved references, list unresolved placeholders and owners, and
   document what needs human review. Keep speculative palette values,
   brand assets, and references out of the proposed design.
6. Prepare a draft for UI/UX Designer sign-off and human approval. After
   both are recorded, finalize the approved project `DESIGN.md` for the
   agreed scope and pass its revision and approval evidence to Frontend
   and QA. Keep pending decisions visible in the draft and out of the
   approved implementation scope.

## Required output

Return the design document or clearly marked draft, scope and requirement
references, decision and trade-off record, observable checks, and approval
evidence or pending decisions with owners. Application implementation
belongs to the Frontend Engineer.
