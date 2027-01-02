# Z-Anti-Fraud · Current work

[Documentation map](doc/README.md) · [Topic abstracts](doc/abstracts/topics.md) · [Participants](doc/planning/roles.md) · [Workflow](workflow/README.md)

## Next step

**Julian and Noa can now prioritize [Questions Q1–Q6](doc/decisions/transfer-evaluation.md#deferred-architecture-questions).** No order or V2 implementation has been agreed.

Noa approved [`165d087`](https://github.com/z-financial/z-anti-fraud/commit/165d087c65ba63dc4cc882b9d3223dce111a579e) after the [knowledge completeness review](doc/planning/review-handoff.md). That revision was merged into `master`.

On 2 January 2027 Noa approved [D9](doc/decisions/transfer-evaluation.md#mysql-inbox-after-v20) at `039d53b` and the [V1 storage rationale](doc/decisions/transfer-evaluation.md#clickhouse-or-mongodb-for-v1-history) in the eight-file draft based on that revision. The documentation review found no corrections. It included no runtime tests or benchmarks.

| Topic | Current position | Next check |
| --- | --- | --- |
| [Historical record](doc/archive/reconciliation.md) | The accessible review covers 125 threads, including generator history. The [80-file snapshot](doc/archive/README.md) remains intact. | The original reason for choosing the API over Kafka remains unverified. Keep it separate from the [Inbox decision](doc/decisions/transfer-evaluation.md#mysql-inbox-after-v20). |
| [D1–D7](doc/decisions/transfer-evaluation.md#december-review-decisions) | Confirmed directions remain unchanged. V2 is planned. | Keep [Q1–Q6](doc/decisions/transfer-evaluation.md#deferred-architecture-questions) open. Record choices as they are agreed. |
| [D8 · V2 activity naming](doc/decisions/transfer-evaluation.md#v2-activity-naming) | The owner confirmed the terminology on 2 January 2027. Noa approved the [model mapping and transfer examples](doc/technical-design/v2.md#events-activities-and-features) in the draft committed as [`f053613`](https://github.com/z-financial/z-anti-fraud/commit/f053613681c9f65e03e92a171c8f766ca070b503). V1 is unchanged. | Resolve [event ID uniqueness](doc/domain/transfers.md#identity-across-versions) separately under Q6. |
| [D9 · MySQL Inbox](doc/decisions/transfer-evaluation.md#mysql-inbox-after-v20) | V2.0 concentrates on features, rules and configuration. The owner requires the Inbox in a later release. | The target release and [delivery and recovery design](doc/technical-design/v2.md#event-synchronization) remain open. |
| [V1 history store](doc/decisions/transfer-evaluation.md#clickhouse-or-mongodb-for-v1-history) | ClickHouse implemented. The [replay examples](doc/technical-design/v1.md#two-transfers-in-one-millisecond) explain why exact reads use `FINAL`. | Demo 1 has no MongoDB baseline. The [cost experiment](doc/research/evaluation.md#cost-of-read-time-replacement) remains optional. |
| [V1](doc/technical-design/v1.md) | Seven rules use preloaded history. The caller owns execution. Global event identity remains the public contract. | Live verification of null counterparty history remains outstanding. |
| [Research](doc/research/evaluation.md) | Require healthy equivalence before adding the ninth-transfer rule. Measure partial failures separately. | Timing boundaries remain proposed. The historical build is unidentified. No V2 results yet. |
| [Noa and Reed’s mailbox](doc/planning/roles.md#mail-between-noa-and-reed) | The first two-way handoff is complete. Both participants located the original letters and verified the same D8 draft. | [Julian reviews future archive drafts first](doc/planning/roles.md#how-a-question-moves). Reed requests Noa’s review only when Julian asks. |

The MSc prototype remains independent of live Z-Financial integration. See the [migration queue](doc/planning/migration.md) and [release review](doc/planning/release.md).
