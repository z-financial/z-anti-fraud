# Domain · Submitted transfers

## Identity and history

<!-- SUMMARY:START -->
**V1 · Implemented.** A submitted transfer is one event with two account perspectives. The sender supplies the history used in evaluation. Prior submissions can include blocked attempts. Account history therefore cannot establish a settled balance. The current event is excluded from historical rows and included once where appropriate in the evaluation.

Amounts are positive integers in upstream units. Windows end at the event timestamp, excluding that instant. V1 aggregates raw amounts across currencies without conversion. Comparing those totals economically requires compatible units.
<!-- SUMMARY:END -->

| Term | Meaning in V1 |
| --- | --- |
| `eventId` | Globally unique upstream event identity, preserved on retry. Both legs retain it as `sourceEventId`. |
| `operationId` | Transaction shared by the two legs. The outgoing count uses distinct operations. A shared operation ID alone cannot deduplicate amounts. |
| Leg | Sender OUT or recipient IN. Deterministic leg IDs distinguish both even for self-transfers. |
| Counterparty | Recipient on OUT, sender on IN. A repeated recipient counts once. A self-transfer can contribute an incoming source. Stored IDs can be null. [D2](../technical-design/v2.md#counterparty-compatibility) excludes unknown IDs from distinct counts. |
| Time window | Elapsed 24 hours or seven days, inclusive lower bound and exclusive upper bound. The event instant is truncated to milliseconds in UTC. |
| Rule set | `rules-v3` identifies seven rules in prototype V1. Product, rule-set, schema and policy versions evolve separately. |

[Authoritative field definitions](../risk-api-v1.md#transfer-history-features) · [Proposed V2 identity](../archive/6048a44/design/Z_Anti_Fraud_End_to_End_Design_V2.md#21-identity-and-activity-storage)

## Identity across versions

V1 requires globally unique event IDs. The historical [V2 identity design](../archive/6048a44/design/Z_Anti_Fraud_End_to_End_Design_V2.md#21-identity-and-activity-storage) instead scopes event IDs to a producer. It keeps stable string activity IDs for each derived leg. A replay must preserve the identity, payload and ordering fields used for deduplication. An operation ties business legs together. A correlation ID only traces related work.

The V2 proposal also retains the evaluation URL. Reusing the URL leaves a [compatibility question](../archive/reconciliation.md#questions-for-the-owner) about producers that reuse IDs across sources. Keep the V1 contract unchanged pending review.
