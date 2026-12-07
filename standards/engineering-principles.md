# Engineering Principles

## Mandatory rules

- Trace behavior and significant technical decisions to approved requirements and constraints. Preserve supported behavior and contracts unless the change calls for a revision.
- Give each module a clear responsibility and put business rules where callers share the same invariant. Keep internal state private and expose the operations callers need to use it correctly.
- Make dependencies and interface contracts explicit. Document inputs, outputs, failure behavior, resource ownership, and side effects when callers depend on them.
- Handle failures where enough context exists to recover or translate them. Preserve the cause for diagnosis, keep sensitive data out of user-facing errors and logs, and prevent partial failure from violating invariants. Release owned resources on success, failure, and cancellation.
- Keep business rules testable in isolation from external systems. Exercise real boundaries in integration tests where correctness depends on storage, protocols, or runtime behavior. Cover meaningful failure cases and regressions.
- Use domain names, familiar language idioms, and straightforward control flow. Document why an invariant or unusual decision exists. Reuse a suitable existing implementation and justify a new abstraction with a concrete responsibility, shared rule, or variation it supports.
- Optimize against a measured bottleneck or a documented requirement. Check the effect on correctness, readability, and operational cost.

## Context-dependent recommendations

Apply SOLID to modules, functions, interfaces, or classes as appropriate to the language.

| Principle | Practical guidance |
| --- | --- |
| Single Responsibility | Group code that changes for the same reason. Split responsibilities when they change independently or require different ownership and tests. |
| Open/Closed | Add an extension point when a real family of variations shares a stable contract. Direct edits keep a single implementation easy to understand. |
| Liskov Substitution | Verify that interchangeable implementations honor the same contract, including error behavior, invariants, and valid inputs. |
| Interface Segregation | Design interfaces around what callers need. Keep unrelated capabilities independent where callers or implementations differ. |
| Dependency Inversion | Let policy define the contracts it needs from infrastructure. Supply concrete dependencies from the application entry point when isolating policy, tests, or interchangeable implementations. |

- Apply DRY to shared knowledge. Consolidate business rules that must change together. Similar-looking code representing independent rules can evolve separately.
- Apply KISS by choosing the simplest design that satisfies current requirements and failure cases. Apply YAGNI by deferring speculative capabilities until a requirement justifies them.
- Use encapsulation to protect invariants and abstraction to expose a focused contract. Prefer composition through functions, modules, or collaborating objects. Use inheritance where the language favors it and substitutability holds.
- Separate input handling, business policy, and external I/O as their complexity warrants. Use cohesive modules with clear interfaces and minimal coupling. Extract reuse where callers share semantics and the resulting interface is easier to maintain.
- Pass dependencies through function arguments, constructors, or explicit configuration. Use dependency injection frameworks only when the scale and lifecycle of wiring justify them.

Use the [Architecture Patterns](architecture-patterns.md) when choosing system boundaries or named patterns.
