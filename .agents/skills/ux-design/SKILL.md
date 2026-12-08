---
name: ux-design
description: Translate approved product requirements into user journeys, interaction design, and implementation-ready UX specifications for human approval.
---

# UX Design

## Activation and Required Inputs

Use when approved requirements need a new or revised user experience. Gather
the requirements, acceptance criteria, approval evidence, known user groups and
tasks, existing flows, and approved design and platform constraints. Read the
[Engineering Principles](../../../standards/engineering-principles.md) and
apply approved project accessibility and responsive standards when available.

## Workflow

1. Map each user group's goals, tasks, and interaction needs to requirements
   and supporting evidence. Label assumptions about users and record missing
   business rules or constraints with their owners.
2. Map journeys from entry points and prerequisites to outcomes. Include
   applicable decision points, alternate paths, interruptions, and recovery.
   Define the information architecture, including grouping, navigation,
   labels, and return paths.
3. Inventory screens by journey and requirement. Use low-fidelity wireframes
   or structured screen specifications to show content priority, controls,
   available actions, and transitions between screens and states.
4. Specify applicable default, loading, empty, error, permission, and success
   states. For each, record the trigger, information shown, available actions,
   and next state. Specify what happens to user input during errors and retries
   where relevant. Trace permission states to approved access rules.
5. Specify keyboard operation, focus order and restoration, labels,
   announcements, and how information remains understandable without color
   alone. Describe reflow, content priority, overflow, and available actions
   across supported viewport sizes and input methods. Flag any gaps in
   approved accessibility targets or viewport requirements.
6. Walk through representative paths and states against acceptance criteria.
   Record observable checks, dependencies, and material decisions. Obtain human
   approval for material UX choices and the final design before handing off
   the affected scope for implementation.

## Required Output

- User groups, goals, and journeys traced to approved requirements.
- Information architecture, navigation, and a screen inventory with wireframes
  or structured specifications, interactions, and state transitions.
- Accessibility and responsive behavior with observable acceptance checks.
- Handoff for the Frontend Engineer and QA Engineer with dependencies,
  unresolved decisions, owners, and approval status with evidence.

## Constraints and Stop Conditions

Pause affected design work when approval or a material business rule is missing.
Route requirement changes to the Product Analyst and human. Do not invent
requirements, approve product requirements, or write frontend code. Use the
[Design System Creation](../design-system-creation/SKILL.md) workflow for the
project-specific `DESIGN.md`.
