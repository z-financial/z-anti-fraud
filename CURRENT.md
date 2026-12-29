# Z-Anti-Fraud · Current work

[Documentation map](doc/README.md) · [Topic abstracts](doc/abstracts/topics.md) · [Participants](doc/planning/roles.md) · [Workflow](workflow/README.md)

## Next step

**Noa’s independent review of the [historical reconciliation](doc/planning/review-handoff.md) comes first.** The merged knowledge base at `4b0e675` was approved. This follow-up captures later decisions and the accessible history as of 29 December 2026. The review of these additions is pending.

| Topic | Current position | Next check |
| --- | --- | --- |
| [Historical record](doc/archive/reconciliation.md) | All listed core discussions and selected related discussions were screened. The [80-file snapshot](doc/archive/README.md) is preserved. | Review source gaps and the global versus source-scoped event ID contract with Julian. |
| [Decisions](doc/decisions/transfer-evaluation.md#december-review-decisions) | D1–D7 agreed. V2 remains planned. | Keep [Q1–Q3](doc/decisions/transfer-evaluation.md#deferred-architecture-questions) deferred through review. |
| [V1](doc/technical-design/v1.md) | Seven rules use preloaded history. The caller owns execution. | Live verification of null counterparty history remains outstanding. |
| [Research](doc/research/evaluation.md) | Compare healthy V1, V2-A and V2-B before adding the ninth-transfer rule. Measure partial failures separately. | Verify run provenance and the proposed measurement procedure. No V2 results yet. |

The MSc prototype remains independent of live Z-Financial integration. See the [migration queue](doc/planning/migration.md) and [release review](doc/planning/release.md).
