# Database Standards

## Design and traceability

Map entities, relationships, cardinality, business invariants, ownership, tenancy, and lifecycle to approved requirements in the logical data model. Translate that contract into a physical schema for the selected engine. Record significant choices about keys, constraints, storage, indexes, transactions, and access controls with the requirements they support and the evidence used to validate them.

- Normalize transactional data around its source of truth to prevent update anomalies. Denormalize for a demonstrated access or latency need and specify how derived data is updated, reconciled, and rebuilt.
- Choose stable primary keys. Enforce separate business uniqueness where applicable. Choose foreign key columns compatible with referenced keys and define what should happen when referenced data changes or is deleted. Use database-enforced referential integrity where supported within the same store. Document equivalent controls and validation where a relationship crosses enforcement boundaries.
- Use unique, check, and not-null constraints for applicable invariants the engine can enforce. Verify how null values affect uniqueness and checks. Design types and precision around domain bounds, units, monetary rounding, and time semantics. Make defaults and conversions explicit.

## Access patterns and performance

- Derive indexes from actual or approved query patterns, including filters, joins, sorting, and uniqueness. Choose composite column order based on those access patterns and the engine's index behavior.
- Use representative data volume, distribution, and parameters to inspect plans and measure performance. Capture relevant scan costs, latency, or contention before and after material tuning. Use a controlled environment for plan tools that execute statements.
- Consider the write cost, disk space, build or maintenance impact, and overlap of each index. Review whether referencing columns need indexes for joins or referential actions, based on workload and engine behavior.

## Transactions and resource management

- Define transaction boundaries around business invariants. Choose isolation and locking behavior based on the anomalies the workflow must prevent, including lost updates or write skew where relevant. Verify the selected engine's guarantees under concurrent access.
- Keep transactions focused and brief, acquire locks in a consistent order where possible, and handle conflicts or deadlocks. Retry the whole transaction only when safe and within the operation's budget. Coordinate external effects separately from local commits.
- Bound connection pools and acquisition waits against service concurrency and database capacity across replicas and jobs. Close or return connections promptly on failure, cancellation, and success. Reset per-request state before a connection is reused.

## Access control, tenancy, and retention

- Use least-privilege database roles and grant only the access required by each runtime, migration, and administrative identity. Separate migration privileges from routine application access. Independently review grants and authorization boundaries.
- Define tenant isolation across keys, references, queries, writes, privileged paths, and background jobs. Apply row-level security where supported and required. Validate policies for reads and writes, privileged bypass paths, and tenant context on reused connections. Where row-level enforcement is unavailable, verify the alternative isolation controls.
- Set retention, deletion, and archival rules from approved requirements. Account for related records, backups, and replicas. Define archive ownership, access, and retrieval and validate that cleanup preserves required data and referential integrity.

## Database review checklist

- [ ] Logical and physical models trace to approved requirements, including ownership, cardinality, and lifecycle.
- [ ] Keys, referential actions, constraints, nullability, types, and precision enforce approved invariants.
- [ ] Denormalized values have a source of truth and a consistency and repair plan, where applicable.
- [ ] Indexes match query patterns, with representative plan or performance evidence for material changes and write costs considered.
- [ ] Transaction scope, isolation, locking, and conflict handling protect invariants in realistic concurrent scenarios.
- [ ] Roles and grants follow least privilege, and independent security review covers authorization and tenant isolation.
- [ ] Connection budgets, cleanup, and per-request state handling are verified.
- [ ] Retention, deletion, and archival behavior is defined and verifiable.
- [ ] Schema changes and backfills follow the [Database Migrations](database-migrations.md) standard.

Record the evidence for applicable checks and the reason for any item that does not apply.
