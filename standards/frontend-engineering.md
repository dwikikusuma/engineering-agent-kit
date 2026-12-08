# Frontend Engineering Standards

Apply these requirements to assigned frontend work and follow the approved
UX handoff, API contracts, and project `DESIGN.md` where available. Use the
[Design System Standards](design-system.md) for shared visual and component
contracts. Keep architecture and tooling consistent with the project.

## Architecture and component contracts

- Organize route or feature code around user workflows. Routes own
  navigation and page composition. Feature code owns workflow coordination
  and connects to the data layer. Shared UI components own presentation and
  interaction semantics. API adapters own transport and translate responses
  into contracts the feature can use. Keep authoritative business rules
  at their approved enforcement boundary.
- Separate responsibilities when they change independently or need distinct
  tests. Use SOLID to keep interfaces focused and dependencies explicit.
  Compose existing primitives and use DRY for behavior or knowledge that
  must change together. Keep local variations local until they share a
  stable contract. Apply KISS and YAGNI when deciding whether to extract
  a component, add a layer, or adopt a pattern.
- Document each shared component's purpose, required inputs, defaults,
  supported variants, events, side effects, and accessibility behavior.
  Declare which inputs or state the caller controls, which the component
  initializes, and what event signals a change. Prevent contradictory prop
  combinations. Prefer named variants for supported choices and composition
  for content variation. Preserve supported caller behavior when evolving
  a public component.
- Inspect the existing component inventory before building a new component.
  Extend a shared component when the change fits its contract and benefits
  its consumers. Use a feature-local composition when the behavior is
  specific to that workflow. Justify material reuse or architecture choices.

Apply [Engineering Principles](engineering-principles.md) and
[Architecture Patterns](architecture-patterns.md).

## State, APIs, and forms

- Give each state a single owner. Keep transient state with the component
  or feature that owns it. Lift it to the nearest common owner when needed.
  Use route or query state for shareable navigation and filters where
  appropriate. Use application-wide state for a demonstrated cross-feature
  need. Derive display values from their sources instead of synchronizing
  copies. Keep editable drafts distinct from persisted records.
- Manage server data through the project's established data access and cache
  conventions. Define query identity, stale data behavior, and invalidation
  after writes. Scope or clear private caches as identity or tenant changes.
  Cancel obsolete work or ignore out-of-order responses. Prevent duplicate
  submission and define retry, reconciliation, and rollback based on the
  approved operation contract. Retry mutations only when safe under that
  contract. Use optimistic updates when reconciliation and failure recovery
  are defined.
- Centralize request encoding and error translation at the API boundary
  where callers share those rules. Handle validation, transport failure,
  conflict, and authentication and authorization outcomes according to
  the API contract. Give users a recovery action when one exists and keep
  sensitive details out of messages and diagnostics. Server enforcement
  remains authoritative for access and input validation.
- Keep field values, touched and pending states, and submission lifecycle
  with the form. Use visible labels, helper text, and native form semantics.
  Validate client-side for timely feedback and map authoritative server
  errors to the appropriate field or form-level message. Preserve permitted
  input on recoverable failure. Associate errors with fields and provide
  a way to find and correct them using the keyboard. Define when successful
  submission resets the form or navigates away.

Apply [Concurrency Patterns](concurrency-patterns.md) and
[Security Standards](security.md) where relevant.

| UI state | Required behavior where applicable |
| --- | --- |
| Loading | Distinguish initial load, background refresh, and pending actions. Preserve usable context when safe, reserve space where practical, and convey meaningful progress. |
| Empty | Distinguish missing records from no results after filtering. Offer an appropriate next action when available. |
| Error | Explain the affected operation, preserve safe input, and provide retry or recovery where supported. |
| Success | Confirm the completed operation and show the resulting state or approved next step. |
| Permission | Use the approved sign-in or denial flow. Clear data the user may no longer see and expose only authorized actions and information. |

## Routing and navigation

Use the project's router and real links for destinations. Check direct entry,
refresh, back and forward navigation, route parameters, and missing routes
where supported. Make the current location apparent. Provide an appropriate
page title and move focus or announce route changes when needed. Apply client
route guards for the intended experience and enforce access at the server.

## Accessibility and responsive behavior

Use WCAG 2.2 AA as the kit baseline for web work and apply any stricter
approved project requirements. Use native semantics, meaningful heading and
landmark structure, visible unobscured focus, logical keyboard order, and
accessible names and descriptions. Convey state without relying on color
alone. Verify contrast, status announcements, focus management, touch target
size, zoom and reflow, and reduced motion where applicable. Exercise relevant
assistive technology paths when needed to verify the behavior. [WCAG 2.2](https://www.w3.org/TR/WCAG22/)

Design for narrow containers and content growth, then adjust when the content
requires a layout change. Keep reading order and actions usable across
supported widths and input methods. Check long labels, text enlargement,
and widths around breakpoint boundaries. Keep horizontal scrolling local
to content that genuinely needs two dimensions, such as some data tables.

## Styling, rendering, and performance

- Consume approved semantic tokens and component variants. Keep styles
  scoped using project conventions. Document intentional global styles
  such as resets, foundations, and themes. Avoid one-off token values,
  specificity escalation, and styles that rely on another component's
  private markup.
- Start with straightforward rendering and control expensive work at its
  source. Reserve space for late content, prioritize critical assets,
  and defer noncritical work where that improves the measured experience.
  Profile representative conditions before adding memoization, windowing,
  or code splitting. Compare before and after measurements against
  approved budgets where applicable and verify affected interaction behavior.

## Testing and evidence

Follow the [Testing Standards](testing.md). Exercise components through
their public interactions and observable outcomes. Cover relevant state
transitions, keyboard flows, and regression cases. Verify API boundaries
and critical routes with integration or browser tests at the fidelity
needed by the requirement. Run applicable build, lint, type, and test
commands using project tooling. Record actual results, environments, and
scope gaps. Use the
[Frontend Quality Gate](../.agents/skills/frontend-quality-gate/SKILL.md)
for evidence and review handoff.
