# Domain · Submitted transfers

## Identity and history

<!-- SUMMARY:START -->
> **Summary**
>
> **V1 · Implemented.** A submitted transfer is one event with two account perspectives. The sender supplies the history used in evaluation. Prior submissions can include blocked attempts. Account history therefore cannot establish a settled balance. The current event is excluded from historical rows and included once where appropriate in the evaluation.
>
> Amounts are positive integers in upstream units. Windows end at the event timestamp, excluding that instant. V1 aggregates raw amounts across currencies without conversion. Comparing those totals economically requires compatible units.
<!-- SUMMARY:END -->

| Term | Meaning in V1 |
| --- | --- |
| `eventId` | Globally unique upstream event identity, preserved on retry. Both legs retain it as `sourceEventId`. |
| `operationId` | Transaction shared by the two legs. The outgoing count uses distinct operations. A shared operation ID alone cannot deduplicate amounts. |
| Leg | Sender OUT or recipient IN. Deterministic leg IDs distinguish both even for self-transfers. |
| Counterparty | Recipient on OUT, sender on IN. A repeated recipient counts once. A self-transfer can contribute an incoming source. V1 covers one recipient per transfer. Stored IDs can be null. [D2](../technical-design/v2.md#counterparty-compatibility) excludes unknown IDs from distinct counts. |
| Time window | Elapsed 24 hours or seven days, inclusive lower bound and exclusive upper bound. The event instant is truncated to milliseconds in UTC. |
| Rule set | `rules-v3` identifies seven rules in prototype V1. Product, rule-set, schema and policy versions evolve separately. |

[Authoritative field definitions](../risk-api-v1.md#transfer-history-features) · [V2 event and activity names](../technical-design/v2.md#events-activities-and-features) · [Historical V2 identity proposal](../archive/6048a44/design/Z_Anti_Fraud_End_to_End_Design_V2.md#21-identity-and-activity-storage)

**Why one counterparty per leg.** The November rule expansion covered transfers with one sender and one recipient. Each leg can therefore name its opposite account. An unknown ID contributes no distinct account. A transfer from A to both B and C would expose the limit of this model. One aggregate OUT row cannot name both recipients. A relationship table could preserve both links, while a graph could help with multi-hop patterns. The owner left multi-recipient transfers outside V1. Neither alternative was ruled out for future work.

## Identity across versions

<!-- SUMMARY:START -->
> **Summary**
>
> **Question Q6 · Deferred.** V1 requires globally unique event IDs. The historical V2 draft identifies an event by producer and event ID. The reviewer proposes using that pair internally while retaining V1's public requirement until a contract decision. A generator can coordinate workers within one ID domain while unrelated domains still issue the same number.
<!-- SUMMARY:END -->

### Two producers and one number

Suppose two producers, `urn:service:transfers` and `urn:service:withdrawals`, both issue `eventId = "10001"`. This is a hypothetical integration case. V1 currently accepts transfers from one registered source.

| Approach | Interpretation and cost |
| --- | --- |
| [V1 global identity](../risk-api-v1.md#example-request) | The repeated ID violates the producer contract. Producers need a common allocation scheme or globally unique references. This is a caller obligation. V1 does not perform a global collision check. |
| [Historical V2 identity](../archive/6048a44/design/Z_Anti_Fraud_End_to_End_Design_V2.md#21-identity-and-activity-storage) | The two events are distinct. Every consumer must retain a stable, trusted source alongside the ID through storage, replay and exclusion. |
| Review proposal | Keep global uniqueness at the V1 boundary and use `(source, eventId)` internally. This would require checking each identity consumer. It would not authorize producers to reuse IDs under V1. |

The V2 draft retains the evaluation URL. Keeping a URL and field names does not resolve a change in meaning. Before any change, decide how to validate the producer namespace and preserve it on retry. V1 routing by source does not authenticate a caller.

### Where a collision matters

- **Deduplication and activities.** V1 derives leg IDs from the upstream ID and direction. The [sorting key](../../src/main/resources/db/clickhouse/account_asset_movements.sql) omits the producer. Equal account, time and derived leg ID can therefore collapse distinct rows under the hypothetical two-producer input. The V2 draft uses source and deterministic activity IDs with stable leg numbers.
- **Exclusion and aggregates.** The [V1 history query](../../src/main/java/com/example/zantifraud/feature/persistence/clickhouse/AccountAssetMovementRepository.java) excludes by upstream ID alone. An otherwise eligible earlier event with the same ID could vanish from the totals. A source-scoped design would need to exclude all legs of the current pair while retaining other sources. Check the separate uniqueness assumption for `operationId` before combining counts across producers.
- **Retries.** Replay of the same submission preserves the event, payload and leg identities. A distinct occurrence needs its own identity. A business operation can tie multiple legs together and a correlation ID can span multiple operations. Neither substitutes for the event key.

### What Z-ID-Generator establishes

Early designs considered globally unique business IDs and a shared generator domain. A coordinated domain can span services. The later Exchange design separates numeric storage IDs from cross-service references and allows independent domains. This avoids forcing unrelated producers into one allocation scheme, but consumers cannot infer global uniqueness from an integer.

At Z-ID-Generator revision `d0428c2`, `IdCodec.buildId` combines time, worker and sequence. A domain or producer identifier is absent from that value. MySQL worker leases and delayed worker reuse protect allocation within the configured domain under its clock assumptions. With matching layouts and epochs, independent domains can encode the same tuple. A common library or database alone cannot establish one namespace.

At Z-Exchange revision `1cd23a1`, the early integration specification allows Wallet and Ledger numbers to overlap. The later Ledger design gives each newly persisted reply its own event reference and reuses it on redelivery. A command reference can span those replies. The [reconciliation record](../archive/reconciliation.md#identity-evidence) explains why that distinction matters. No cross-project rule mandates a particular anti-fraud key.

**Proposed review cases.** Compare a retry with a second producer using the same ID. Check both same-account, same-time storage and an earlier eligible row. Verify one logical contribution per submission, no lost history, both legs excluded for the current event and unchanged behavior for valid V1 callers. These are design checks awaiting discussion.
