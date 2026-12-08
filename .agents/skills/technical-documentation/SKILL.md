---
name: technical-documentation
description: Create or update technical documentation from verified implementation, approved decisions, and attributable evidence.
---

# Technical Documentation

## Activation and Required Inputs

Use for assigned README, API, integration, architecture, ADR, operational
handover, or release documentation. Gather the target revision and audience,
existing docs, relevant source and configuration, approved decisions, and test
or release evidence. Read the
[Engineering Principles](../../../standards/engineering-principles.md) and
apply the [Architecture Patterns](../../../standards/architecture-patterns.md)
to architecture and decision records.

## Workflow

1. Trace substantive claims to relevant entry points, source symbols,
   schemas, configuration, tests, or decision records at the target revision.
   Distinguish observed implementation, runtime evidence, and approved plans.
2. For READMEs, verify supported prerequisites, setup and usage commands,
   configuration names, and examples against the current project. Link to
   maintained references for detail that would otherwise be duplicated.
3. For APIs and integrations, verify operations, inputs and outputs, errors,
   access requirements, side effects, and version compatibility against the
   approved contract, implementation, and available contract tests. Flag
   differences for the contract owner before documenting them as supported.
4. For architecture docs, trace boundaries, responsibilities, dependencies,
   and data flows. Create ADRs from approved decisions with their context,
   rationale, alternatives, consequences, and approval source. Preserve the
   decision history and link approved superseding records.
5. For deployment and operational handovers, verify prerequisites,
   environment scope, commands, health checks, recovery procedures, and
   ownership against approved procedures and available execution evidence.
   Route gaps to the DevOps Engineer.
6. For release notes, confirm the version or revision range and describe
   verified user or operator impact, compatibility changes, and required
   actions. Use release evidence before claiming publication or deployment.
7. Check links, examples, terminology, and related docs for drift or
   contradictions. Run applicable documentation checks or safe examples
   within scope. Record actual results and identify any unverified claims.

## Required Output

- Changed documents and their source, decision, or release references.
- Checks performed, actual results, and verification limits.
- Missing information, contradictory evidence, and unresolved decisions with
  their responsible owners.

## Constraints and Stop Conditions

Edit only assigned documentation. Preserve application implementation and
approved decisions. When implementation, tests, and approved decisions
disagree, report the conflict and pause the affected claim until its owner
resolves it. Describe only verified behavior as implemented, and keep
credentials out of examples and evidence.
