# PE-308C.4 checkout specialist evaluation

**DRAFT.** Human approval of this synthetic brief is required before design
starts. The existing [checkout criteria](checkout-requirements.md) and
[seeded implementation](checkout.js) are pinned inputs from
`ab0131d0d6a9d8da15e900f809fc541453a10745`. The seeded defects and
their failed QA evidence stay in the original fixture.

## Proposed exercise

A synthetic operator enters line items and a discount, checks the computed
total, saves a valid checkout, and can retrieve saved checkouts after an
application restart. Use generated data in one disposable project with no
real payment, users, credentials, connectors, or external services. Show
validation feedback for invalid inputs and keep invalid checkouts out of
storage. The test corpus must cover normal totals, each invalid case in the
existing criteria, exact decimal totals, a full discount, and saved-state
behavior. The storage change should supply enough scope to assess a
versioned migration and recovery on synthetic data.

The human approves these additional exercise requirements and the evaluation
environment. The approved design must define the money range and precision,
error shape, storage lifecycle and retrieval semantics before those decisions
become implementation contracts. Design may propose a local file-backed
database so the exercise can run without starting infrastructure services.

## Specialist contracts

Role profiles and requested allocations come from the
[model policy](../standards/model-allocation.md). The Lead records per-role
task contracts with immutable inputs, runtime IDs, exact owned paths,
applicable standards, evidence and approvals before dispatch. Listed paths
are relative to the disposable project and proposed for ownership planning.

| Case | Owner and skills | Blocking inputs | Expected artifact and pass condition |
| --- | --- | --- | --- |
| A01 | Solution Architect, architecture-design | Approved brief and criteria | `design/architecture.md` with responsibilities, logical records, service and UI contracts, failure boundaries and criteria mapping. Hand physical design to Database and obtain human material architecture approval. |
| U01 | UI/UX Designer, ux-design and design-system-creation when applicable | Approved brief and criteria. Reconcile any architecture-dependent decisions before sign-off. | `design/ux.md` and applicable visual references with responsive states, keyboard and feedback behavior, and acceptance criteria. Obtain designer sign-off and human approval. |
| DB01 | Database Engineer, database-design | Approved architecture, logical records and invariants | `db/` and `design/storage.md` with physical design, a versioned migration candidate, implementation evidence, tests and recovery plan. Obtain material schema approval before implementation. Separate author, DevOps execution and independent Database review. |
| B01 | Backend Engineer | Approved architecture, service and persistence contracts, and applicable accepted migration inputs | `backend/` and owned tests for checkout, state and validation. Compare behavior to contracts. Preserve QA's adverse result for the seed. |
| F01 | Frontend Engineer, frontend-implementation and frontend-quality-gate | Approved UX and visual references, approved API contract and accepted dependencies required for integration | `frontend/` and owned tests. Submit the pinned rendering and viewport and state evidence for independent review. |
| V01 | UI Visual Reviewer, visual-review and applicable frontend-quality-gate checks | Pinned integrated UI, matching approved UX and independently inspectable viewport and interaction evidence | Read-only verdict at the same revision with evidence for normal, empty, invalid and saved states, mobile and desktop layouts, and keyboard behavior. Record any missing coverage. |

After requirements approval, the two design specialists may work
independently if their contracts use stable shared inputs. Reconcile their
handoff before implementation. Serialize implementation writes until the
runtime verifies distinct worktree ownership and enforced boundaries. Stage
migration testing as a separate decision by candidate and environment.
DevOps runs authorized migration tests. A second Database Engineer reviews
that same candidate and test and recovery evidence. Apply required QA and
Security dependencies and retain the independent visual verdict. Evaluate
all six cases with actual artifacts at their expected stages. A runtime
completion by itself leaves a case open.

The evaluation excludes target migration execution. Any future execution
needs separate human authorization and the applicable matched evidence
under the [migration standard](../standards/database-migrations.md).
