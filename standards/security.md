# Security Standards

## Mandatory rules

- Design security into requirements and architecture. Before security-sensitive
  work, document assets, actors, entry points, data flows, trust boundaries,
  and plausible threats and business abuse. Map security controls and validation
  to those threats. Revisit the assessment when material boundaries or
  assumptions change.
- Default to deny and grant the least privilege required by each user, service,
  job, build, and operator. Apply defense in depth at relevant boundaries and
  make failure behavior explicit. Independently review sensitive enforcement
  paths and verify which controls are active.
- Verify identities using established authentication mechanisms. Validate
  applicable token signatures, issuers, audiences, and expiry. Define session
  expiry, rotation on privilege changes, invalidation, and account recovery.
  For browser sessions, scope cookies and apply Secure, HttpOnly, and
  appropriate SameSite settings.
- Enforce authorization on the server for each operation and specific
  resource, including sensitive fields and bulk operations where applicable.
  Derive tenant and membership from trusted identity and authorized context.
  RBAC grants operation permissions. Also enforce ownership and tenant scope
  on individual objects to prevent insecure direct object references (IDOR)
  and broken object-level authorization (BOLA). Cover alternate entry points,
  service identities, jobs, admin paths, and exports where present.
- Treat inputs as untrusted at every boundary. Validate shape, size, allowed
  values, and business semantics. Bind data as SQL parameters and allowlist
  dynamic identifiers. Use context-appropriate output encoding or approved
  sanitization to prevent XSS. For state-changing requests with ambient browser
  credentials, enforce CSRF protection. For server-side outbound requests
  influenced by input, restrict destinations and schemes, enforce egress
  policy, and validate redirected destinations and resolved addresses to
  prevent SSRF.
- For uploads and imports, enforce size and type limits, generate storage
  identifiers, constrain extraction and storage paths, and prevent execution
  or unintended public serving. Authorize access to stored files. Treat file
  metadata and parsed contents as untrusted.
- Keep credentials and keys in approved secret storage. Separate them by
  environment and identity. Plan rotation and revocation. Never access,
  print, expose, or commit credentials as part of agent review. Keep sensitive
  data out of errors, logs, traces, and test artifacts. Limit collection,
  retention, and access to sensitive data and audit records.
- Encrypt sensitive traffic with authenticated transport and validate peer
  identity. Determine at-rest encryption needs from data classification,
  storage exposure, and approved requirements. Account for backups, replicas,
  and key access when encryption is required.
- Separate database runtime, migration, and administrative roles. Review
  effective grants, inherited privileges, ownership, and access through views
  or privileged routines. Where row-level security (RLS) enforces isolation,
  verify read and write policies using effective runtime roles. Identify
  bypass by owners and privileged roles under the actual engine semantics.
  In PostgreSQL, owners normally bypass RLS unless forced. Superusers and
  roles with `BYPASSRLS` always bypass it. Keep routine runtime identities
  out of privileged paths and reset tenant context on pooled connections.
  Document and verify equivalent isolation where RLS is unavailable.
  [PostgreSQL row security documentation](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)
- Preserve authorization and tenant isolation across caches, messages, and
  asynchronous work. Scope keys, topics or routing, and consumer access to
  the contexts they serve. Account for stale permissions, context propagation,
  retries, duplicate delivery, and concurrent state changes where relevant.
- Review direct and transitive dependencies, build inputs, and deployment
  artifacts for provenance, known vulnerabilities, and effective exposure.
  Use trusted sources and review dependency or lockfile changes. Limit
  deployment and CI permissions, restrict ingress and egress to approved
  needs, and keep administrative surfaces and unsafe debug defaults out of
  public exposure.
- Maintain targeted security regression tests for relevant controls and
  corrected defects. Test expected denies and absence of unauthorized
  disclosure or mutation. Use isolated approved environments and synthetic
  data. Testing against production or external systems is prohibited without
  explicit human authorization for the target, scope, and methods.

## Context-dependent controls

Select controls based on the threat assessment and system constraints. Record
why they apply, their limits, and how to verify them.

| Risk | Controls to consider |
| --- | --- |
| Sensitive authentication or operations | Multifactor or step-up authentication, tighter session limits, and alerts for unusual account events. |
| Resource consumption or business abuse | Rate limits and quotas scoped to applicable identities, tenants, or endpoints. Bound queues and expensive operations. Verify responses and recovery under expected load. |
| Replay or duplicate effects | Verify message authenticity and freshness where applicable. Scope idempotency keys to tenant and operation, check input consistency, and coordinate deduplication atomically with protected effects where required. Define retention and expiry behavior. |
| Untrusted documents or archives | Quarantine, content scanning, sandboxed parsing, and decompression limits where justified. |
| Supply-chain or deployment integrity | Reproducible builds, inventory or SBOM, verified signatures and provenance, isolated build workers, and restricted artifact publication as appropriate. |

## Review evidence

Use read-only inspection and existing evidence by default. Trace controls
through application, effective runtime policy, and configuration. Automated
scanner results are leads that require analysis of applicability, reachability,
and impact.

Record the revision, scope, affected assets and boundaries, triggering
conditions, severity and rationale, source or test evidence, impact, remediation,
and a safe verification method. Distinguish confirmed vulnerabilities from
unverified risks and record missing validation and residual risk. A scoped
review verdict does not establish system-wide security or authorize release.

## References

- Web application control requirements and verification guidance. [OWASP Application Security Verification Standard](https://owasp.org/projects/asvs/)
- API authorization, resource consumption, and business abuse risks. [OWASP API Security Top 10](https://api-security.owasp.org/)
- Secure development lifecycle and software supply-chain practices. [NIST Secure Software Development Framework](https://csrc.nist.gov/pubs/sp/800/218/final)
