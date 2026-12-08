# Design System Standards

The kit sets requirements for token meaning, component behavior, accessibility,
and change control. Each project chooses its visual identity, token values,
layout character, and component presentation. Record approved choices in
the project's `DESIGN.md` using the [template](../templates/DESIGN.md.template).
Reuse the project's existing system when it meets the requirements.

## Design tokens

Define a shared source for theme values. Map reusable primitives to semantic
roles and use those roles in components. Add component-specific tokens when a
component needs an independent contract. Document each role, its theme and
state mappings, and any required pairings. The role names below illustrate
the required coverage. Use the project's naming conventions and define the
values in its approved design.

| Token family | Required coverage where applicable |
| --- | --- |
| Semantic colors | Define surfaces, text, muted text, borders, actions, focus, and feedback for information, success, warning, and error. Pair foregrounds with supported backgrounds. Define hover, active, selected, and disabled treatments and verify applicable contrast across themes. |
| Typography scale | Define roles for headings, body, labels, and supporting text, with size, family and fallback, weight, and line height for each role. Preserve meaning when text wraps or grows. |
| Spacing | Define a scale for component insets, control gaps, groups, and section separation. Keep relationships evident at supported densities. |
| Border radii and borders | Define corner roles, border widths and styles, and semantic border colors for surfaces, controls, dividers, and interactive states. |
| Elevation and shadows | Define surface levels and corresponding shadow or border treatments. Use elevation to explain hierarchy or interaction, such as an overlay above its anchor. |
| Breakpoints | Define viewport and container thresholds where the product's content changes layout. Document the intended reflow and test adjacent widths. |
| Z-index | Define named layer roles and their order for content, sticky elements, popovers, dialogs, and notifications as applicable. Document stacking context and use the project's overlay or top-layer conventions. |
| Motion and transitions | Define duration, easing, and permitted motion by purpose. Provide reduced-motion behavior that preserves information and state changes. |

## Component specifications

Define only components the project needs. Specify purpose, anatomy, semantic
element or role, token bindings, variants and content constraints, public
inputs and events, responsive behavior, keyboard and focus behavior,
applicable interaction states, and observable acceptance checks.

| Component | Shared behavior to specify |
| --- | --- |
| Buttons | Action labels, hierarchy, activation, and pending or disabled semantics. Use links for destinations. |
| Inputs | Label, value, hint, required or read-only state, error association, and supported input constraints. |
| Selects | Selection, label, option behavior, and unavailable choices. Prefer a native select when it meets the need. |
| Checkboxes | Independent toggles, labeled groups, and mixed state if supported. |
| Radio groups | One selection per labeled group with consistent keyboard behavior. |
| Cards | Content hierarchy and action placement. Keep separate controls independently operable. |
| Tables | Headers and cell relationships, sort state, applicable row actions, and a usable overflow strategy. |
| Dialogs | Accessible title, initial focus, modal focus containment when modal, dismissal, and focus restoration. |
| Navigation | Named regions, current location, narrow layout, and usable opening, closing, and return paths. |
| Alerts and notifications | Message severity, announcement behavior, persistence, dismissal, and any recovery action. |
| Badges | A meaningful status or category with readable text and cues beyond color. |
| Dropdowns | Define whether the trigger reveals actions, navigation, or choice controls. Match the keyboard and focus behavior to that purpose. |
| Loading indicators | Meaningful busy or progress semantics, with a determinate value when known and useful. |
| Empty states | An explanation specific to the cause and an actionable next step when available. |

## Visual principles

- Establish hierarchy from the user's task and content. Make primary
  information and actions easy to locate using scale, position, and contrast.
- Align related elements and use whitespace to express grouping. Choose
  content density for the task and verify readability at realistic lengths.
- Preserve consistent focus, hover, active, selected, invalid, pending, and
  disabled treatments where each applies. Follow the accessibility and
  responsive requirements in [Frontend Engineering](frontend-engineering.md).
- Give the product a recognizable visual direction tied to its audience and
  use. Document why a visual device serves hierarchy, navigation, feedback,
  or identity. Omit filler badges, decorative controls, and template
  sections that add no information. Palette, typography, motif, imagery,
  and density may differ by project.

## Governance

The UI/UX Designer owns token and component specifications and signs off
on project design decisions for human approval. The Frontend Engineer
maintains the corresponding implementation and maps it to the approved
specification. The human approves material visual and interaction choices,
including material deviations. Record the approved design revision and
decision references.

Reuse approved variants first. Propose an extension with affected consumers,
accessibility implications, compatibility, and verification. Keep a
workflow-specific composition local until there is a shared contract.
Document a proposed deviation with its scope, rationale, owner, and review
condition. Bring it to the UI/UX Designer and obtain human approval for
material deviations before implementing the affected scope.

For deprecations, name the replacement, affected consumers, migration
instructions, and removal criteria. Preserve supported usage through the
agreed migration and verify consumers before removal. Update specifications,
token mappings, and checkable examples with the implementation. Review
component and token changes against current product needs and independent
visual and functional evidence. The human retains final design and
release approval.
