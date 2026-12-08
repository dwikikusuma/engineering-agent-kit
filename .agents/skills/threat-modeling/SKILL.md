---
name: threat-modeling
description: Assess threats and business abuse for a proposed design or a material change to assets, privileges, data flows, or trust boundaries.
---

# Threat Modeling

## Activation and required inputs

Use when assigned to model threats for a proposed feature or architecture, or
when a change materially affects an existing threat model. Gather approved
requirements and scope, architecture or design proposals, data classification,
actor and privilege definitions, deployment boundaries, and available
implementation or control evidence.

Read [Security Standards](../../../standards/security.md),
[Engineering Principles](../../../standards/engineering-principles.md),
[Architecture Patterns](../../../standards/architecture-patterns.md), and
[Testing Standards](../../../standards/testing.md). Apply
[Database Standards](../../../standards/database.md),
[Database Migrations](../../../standards/database-migrations.md), and
[Concurrency Patterns](../../../standards/concurrency-patterns.md) as applicable.

## Workflow

1. Establish business context and identify sensitive data, operations, and
   other assets. Record why each asset matters.
2. Identify users, services, operators, other actors, intended privileges,
   and assumptions about their identities and access.
3. Map components, entry points, data stores, data and control flows, and
   trust boundaries. Mark proposed and unknown boundaries.
4. Identify plausible threats and business abuse cases at those boundaries.
   Record prerequisites and affected assets.
5. Apply a suitable classification when useful. STRIDE covers spoofing,
   tampering, repudiation, information disclosure, denial of service, and
   elevation of privilege. Also consider abuses of legitimate operations.
6. Evaluate impact and likelihood. Document assumptions and uncertainty
   about exposure, prerequisites, and control effectiveness.
7. Identify existing controls backed by evidence and label proposed
   controls and unverified claims.
8. Map controls to threat IDs, enforcement points, and owners. Record gaps
   where a control is missing or insufficient.
9. Define observable validation requirements for controls, including
   permitted and denied outcomes where applicable.
10. Record residual risks and decisions requiring human approval, with
    owners and evidence needed to resolve them.

## Required outputs and evidence

- Scope, assets, actors, privileges, assumptions, and a flow map with
  entry points and trust boundaries.
- Threat register with stable IDs, abuse conditions, affected assets,
  impact, likelihood, and uncertainty.
- Mapping from threat IDs to existing and proposed controls, source
  references, and defensive validation requirements.
- Residual risks, evidence gaps, owners, and outstanding approval decisions.

Cite the design revision, source locations, and available validation artifacts.
Record what is observed, proposed, or unknown. Credit a control as effective
only within the limits of its evidence.

## Constraints and stop conditions

Do not invent architecture, deployed controls, or approvals. If a missing
input prevents a credible assessment, stop work on that boundary and report
the gap. Use read-only analysis. Do not run probes, access credentials, or
change controls. Return proposed mitigations to their owners for review.
