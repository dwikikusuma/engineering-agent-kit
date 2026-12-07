# Concurrency Patterns

## Required design decisions

Justify concurrency with a workload need such as a latency target, throughput requirement, or responsiveness guarantee. Compare sequential and batched approaches first. Record the expected benefit, resource budget, ordering requirements, and failure behavior. Measure performance under representative load when performance motivates the decision.

Define the owner and lifetime of tasks, queues, and shared resources. Specify the maximum in-flight work, how overload is handled, how results and failures reach the caller, and what happens to queued or active work on cancellation or shutdown.

## Patterns and limits

| Pattern | Guidance |
| --- | --- |
| Fan-out | Split independent work across bounded tasks. Account for per-request fan-out and aggregate pressure from concurrent callers. Preserve ordering only where required. |
| Fan-in | Aggregate results under an explicit completion policy, such as all results, quorum, or first success. Define output ordering, error reporting, and cancellation or cleanup of remaining tasks. |
| Worker pool | Bound the number of workers and size the pool against the limiting resource, including CPU, memory, connection capacity, or dependency quotas. Define who starts, supervises, and stops workers. |
| Producer-consumer | Use a bounded queue to decouple arrival from execution. Define queue capacity, ownership, acknowledgment timing, and how work is retried or recovered after worker failure. |
| Backpressure | Propagate saturation by slowing producers, rejecting work, or shedding work under an explicit policy. Bound queue growth and monitor depth, age, and rejections. |

Set bounds on both active and waiting work where the system admits requests or enqueues jobs. Use shared limits where independent callers compete for one constrained resource. Coordinate concurrency budgets across processes when aggregate pressure matters.

## Failure, cancellation, and shutdown

- Set end-to-end deadlines for time-bounded operations and propagate the remaining budget to dependent work. Make blocking waits and queue operations cancellable where supported. Account for effects that may already have committed when a caller times out.
- Decide whether failures stop siblings or allow partial results. Surface failures to a caller or supervisor and observe task completion. Include enough context to diagnose a failed unit of work.
- Retry eligible transient failures with bounded attempts, exponential backoff, and jitter. Respect deadlines and server retry guidance, account for retries at other layers, and retry side effects only when safe under the operation's idempotency contract.
- Prefer immutable data, isolated ownership, or message passing for shared-state coordination. Where mutable state is shared, synchronize the full invariant, keep critical sections short, use a consistent lock order, and avoid blocking I/O or callbacks while holding locks.
- Release resources on every exit path, including cancellation and partial initialization. On graceful shutdown, stop admitting work, drain or hand off accepted work within a deadline, then cancel or terminate remaining work according to its recovery policy. Close resources after their users finish or relinquish them.
- Expect duplicate processing when work can be redelivered or retried after an uncertain outcome. Scope idempotency keys to the operation and owner, coordinate deduplication with the protected effect, and acknowledge durable work at the point required by the delivery contract. Define replay and key retention together.

## Review and verification

Test saturation, cancellation, deadline expiry, concurrent failure, retries, duplicate delivery, and shutdown where applicable. Force relevant interleavings with synchronization points and use race detection when supported. Verify ordering and shared invariants under contention, check lock ordering for deadlock risks, and confirm tasks, queue capacity, connections, and other resources are reclaimed.

Use the [Architecture Patterns](architecture-patterns.md) for messaging and resilience choices and the [Database Standards](database.md) for transactional concurrency.
