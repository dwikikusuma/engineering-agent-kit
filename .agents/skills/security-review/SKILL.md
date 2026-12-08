---
name: security-review
description: Independently review an assigned security-sensitive design or implementation using read-only inspection and defensible evidence.
---

# Security Review

## Activation and required inputs

Use when assigned an independent security review of a design, implementation,
or configuration. Gather scope and authorization, the reviewed revision,
approved requirements, architecture and applicable threat model, relevant
source and redacted configuration, and available security validation evidence.

Read [Security Standards](../../../standards/security.md),
[Engineering Principles](../../../standards/engineering-principles.md),
[Architecture Patterns](../../../standards/architecture-patterns.md), and
[Testing Standards](../../../standards/testing.md). Apply
[Database Standards](../../../standards/database.md),
[Database Migrations](../../../standards/database-migrations.md), and
[Concurrency Patterns](../../../standards/concurrency-patterns.md) as applicable.

## Workflow

1. Establish revision, review scope, independence, and authorization.
   Record environment and permitted methods.
2. Read approved requirements, architecture, and the applicable threat model.
   Identify affected assets, boundaries, assumptions, and control objectives.
3. Trace authentication, session, and authorization paths across applicable
   entry points, including alternate and privileged paths.
4. Check ownership, operation and object-level permissions, role changes,
   and tenant scoping, including bulk reads, writes, exports, and jobs.
5. Review effective database roles, grants, ownership, RLS, tenant context
   lifecycle, and engine-specific privileged bypass paths.
6. Review input validation, output handling, injection defenses, file
   handling, secrets handling, and sensitive data exposure.
7. Inspect cache and message isolation, replay and idempotency controls,
   and concurrency risks where applicable.
8. Inspect dependency, build, and deployment evidence for relevant
   vulnerabilities, unnecessary privileges, and unintended exposure.
9. Review security test evidence against the revision, effective roles,
   configuration, and expected control behavior. Treat scanner results as
   leads and verify applicability, reachability, and impact from evidence.
10. Report actionable findings and evidence gaps, with a scoped verdict and
    a safe verification method for each finding.

## Required outputs and evidence

Report revision, scope, assumptions, independence, and affected assets and
trust boundaries. Group confirmed vulnerabilities and unverified risks
separately. For every finding include:

- Stable finding ID.
- Severity and rationale based on impact, exposure, and prerequisites.
- Affected file or component, including source lines where available.
- Triggering conditions.
- Evidence with provenance, revision, and configuration where known.
- Security impact.
- Recommended remediation.
- Suggested verification through defensive assertions, configuration inspection,
  or review of existing evidence in the authorized scope.

Distinguish observed facts from assumptions. Report missing evidence,
limitations, and residual risks. Use `REQUEST_CHANGES` when a blocking defect,
required evidence gap, or unresolved independence issue prevents approval.
Use `APPROVE` when required evidence supports the reviewed scope with no
blocker. The human owns release and risk acceptance.

## Constraints and stop conditions

Use read-only inspection and existing evidence by default. Do not modify
implementation, infrastructure, policies, or security settings, access or
expose credentials, develop or run exploits, execute unauthorized scans or
destructive tests, or contact external targets without explicit human
authorization. Stop affected work when scope, independence, authorization,
or environment safety cannot be established. Report the blocker and the
facts supported by available evidence. Preserve required independent
database migration review.
