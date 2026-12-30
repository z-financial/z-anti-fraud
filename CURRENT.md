# Z-Anti-Fraud · Current work

[Documentation map](doc/README.md) · [Topic abstracts](doc/abstracts/topics.md) · [Participants](doc/planning/roles.md) · [Workflow](workflow/README.md)

## Next step

**Noa’s [knowledge completeness review](doc/planning/review-handoff.md) is next.** Noa approved [`fdd96cd`](https://github.com/z-financial/z-anti-fraud/commit/fdd96cd41b4c2bbd4aa8778c3a4ab243fa55e252) for merging. The six deferred questions do not block the documentation merge. The 30 December additions await review.

| Topic | Current position | Next check |
| --- | --- | --- |
| [Historical record](doc/archive/reconciliation.md) | The accessible review covers 125 threads, including generator history. The [80-file snapshot](doc/archive/README.md) remains intact. | Check whether the shared documents explain the evolution and evidence gaps without access to private conversations. |
| [D1–D7](doc/decisions/transfer-evaluation.md#december-review-decisions) | Confirmed directions remain unchanged. V2 is planned. | Keep [Q1–Q6](doc/decisions/transfer-evaluation.md#deferred-architecture-questions) open. Julian and Noa will set priorities after the completeness review. |
| [V1](doc/technical-design/v1.md) | Seven rules use preloaded history. The caller owns execution. Global event identity remains the public contract. | Live verification of null counterparty history remains outstanding. |
| [Research](doc/research/evaluation.md) | Require healthy equivalence before adding the ninth-transfer rule. Measure partial failures separately. | Timing boundaries remain proposed. The historical build is unidentified. No V2 results yet. |

The MSc prototype remains independent of live Z-Financial integration. See the [migration queue](doc/planning/migration.md) and [release review](doc/planning/release.md).
