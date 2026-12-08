# Testing Standards

## Mandatory rules

- Choose test depth based on business impact, likelihood of failure, changed
  architecture boundaries, and the cost of detecting a defect late. Trace
  approved requirements, acceptance criteria, and business invariants to stable
  scenario IDs and evidence. Flag ambiguous or untestable criteria and record
  uncovered risks and the reasons for any omissions.
- Cover applicable positive, negative, boundary, failure, and regression
  scenarios. Assert observable results and durable side effects, including
  absence of unintended writes, disclosures, or events after denial or failure.
  Startup and health checks provide smoke evidence only. Coverage percentages
  may help locate untested code. Never use arbitrary percentages as a quality gate
  in place of meaningful scenarios.
- Make automated tests deterministic and independent. Control clocks, randomness,
  and external effects where needed. Give each test or worker isolated state,
  with versioned fixtures, explicit setup, and cleanup on success and failure.
  Use representative synthetic data, including legacy shapes and edge cases.
  Keep fixtures free of production data and credentials.
- Verify the revision, scope, and environment before execution. Use approved,
  isolated targets and dependencies. Make applicable tests reproducible in CI
  with declared versions and prerequisites, explicit commands, bounded waits,
  exit codes, and diagnostic artifacts free of sensitive data.
- Protect integration boundaries with tests of real behavior where correctness
  depends on it. Avoid stubbing the adapter, policy, or persistence behavior
  under test. Treat double-based results as evidence only for the behavior
  actually exercised.
- Add or update a targeted regression check for a fixed defect where feasible.
  Demonstrate detection of the defect where practical and record any gap.
  Change assertions only to reflect approved behavior or correct a demonstrated
  test defect. Never weaken them to conceal an implementation failure.
- Preserve the first result of a flaky test. Record the seed, ordering, timing,
  environment, and logs where relevant. Investigate shared state, timing, and
  environment drift. Use focused reruns to diagnose the cause. If quarantine is
  needed, record its scope, owner, impact, and conditions for restoring coverage.

## Required checks where applicable

| Changed behavior or risk | Evidence to collect |
| --- | --- |
| Concurrent operations | Force relevant interleavings with synchronization points. Check invariants under contention, duplicate effects, ordering, rollback, retries, cancellation, and resource cleanup as relevant. Apply [Concurrency Patterns](concurrency-patterns.md). |
| Persistence and migrations | Exercise valid and rejected writes on a supported database engine. Verify constraints, rollback, upgrades from representative existing states, supported application/schema combinations, and applicable backfill restart and recovery. Follow [Database Standards](database.md) and [Database Migrations](database-migrations.md). |
| Authorization and tenant isolation | Check allowed and denied operations as the relevant roles, across owners and tenants, using synthetic identities and objects. Check absent or expired identity where applicable. Verify both the response and resulting state using the effective runtime roles. Apply [Security Standards](security.md). |
| API or message contracts | Verify supported consumer and provider combinations, schemas, serialization, error semantics, and compatibility of existing clients or consumers during rollout. Check applicable pagination, ordering, and duplicate delivery semantics. |
| User-facing behavior | Exercise real interactions and applicable success, loading, empty, error, and permission states. Check keyboard navigation, focus, accessible names and announcements, and behavior at representative viewport sizes under the approved frontend standards. |

## Context-dependent recommendations

| Test level | Choose it for |
| --- | --- |
| Unit | Fast feedback on business rules, invariants, and isolated error handling. |
| Integration | Composition, transactions, engine semantics, and real adapters or transports. Use isolated real dependencies where behavior depends on them. |
| Contract | Compatibility across independently changing consumers and providers. Verify doubles against the real contract when using them. |
| End-to-end | Critical workflows and risks that emerge only across deployed components or through the actual user interface. |

- Treat regression as a purpose that can be served at any level. Prefer the
  smallest test that faithfully detects the defect. Layer checks when each
  answers a different question.
- Use fakes or mocks for controlled clocks, rare failures, and unavailable or
  unsafe external services. Use a local protocol-compatible substitute where
  it preserves the semantics under test. Record material behavior the substitute
  cannot verify and seek appropriate integration evidence.
- Run performance checks when an approved objective or credible regression risk
  warrants them. Use a bounded, representative workload, record the baseline
  and measurement conditions, and compare latency, throughput, or resource use
  against the relevant objective. Report variability and measurement limits.

## Evidence and reporting

Record the revision, environment, prerequisites, data setup, exact commands,
exit codes, scenario outcomes, and artifact locations. Report defects with
preconditions, reproduction steps, expected and actual results, impact, and
supporting evidence. Distinguish implementation, test, and environment failures.

| Status | Meaning |
| --- | --- |
| `PASS` | The scenario ran and met its expected result. |
| `FAIL` | The scenario ran and its expected result was not met. |
| `BLOCKED` | A missing prerequisite, approval, or safe environment prevents a result. |
| `SKIPPED` | The suite or test plan explicitly skipped the scenario. Record why. |
| `NOT_RUN` | The scenario was not attempted. Record why. |

Only executed, verified scenarios count as passes. Report gaps and residual
risks alongside the scope recommendation. Human approval governs release.
