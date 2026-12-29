# Historical discussion reconciliation

29 December 2026 · Source baseline `4b0e675` · [Decision register](../decisions/transfer-evaluation.md) · [Independent review](../planning/review-handoff.md)

This review traces how earlier choices became the current design. Use the linked product, technical and research pages for present requirements. The [80-file snapshot](README.md) remains unchanged.

## Coverage and limits

| Source | Threads listed | Examined | Scope |
| --- | ---: | ---: | --- |
| ChatGPT Software Project | 27 | 27 | 25 active and 2 archived. Research scope, sources, data model, design alternatives and prototypes. |
| ChatGPT Z-Anti-Fraud | 1 | 1 | Merged review, owner agreement, subsequent handoff. |
| Local Codex Z-Anti-Fraud | 11 | 11 | Prototype, tests, demo, design discussions and this migration through the handoff. |
| ChatGPT Z-Financial | 105 | 59 | 3 active and 56 archived examined for overlapping service boundaries, identities, delivery and recovery. |
| Local Codex Z-Exchange | 76 | 14 | 9 active and 5 archived examined for wallet, ledger, integration, idempotency and messaging. |

Screened active and archived listings. Examined owner messages and available assistant replies by topic. Counts include forks, including the same early V2 discussion in two local threads. Shared turns count once as evidence. Adjacent projects were sampled by relevance. No separate ChatGPT Z-Exchange project or local Z-Financial thread appeared in the listings.

Some prompts have no visible reply. One early exploratory assistant response reached the text limit. Attachment references do not establish file contents. Recovered documents were checked where available. Tool logs, attachments and deleted or inaccessible history are outside this review. A private register preserves source locations, speaker, date, limits and selected findings. No conversations were moved or published.

## Decisions recovered

| Topic | What the evidence supports | Where it applies |
| --- | --- | --- |
| Research scope | The owner chose an independent event-driven prototype. A fifth question on context and non-invasive integration was dropped because it was difficult to measure independently. | [Four research questions](../research/evaluation.md). Wallet, Ledger and a complete exchange remain separate engineering work. |
| Mandatory limits | The owner chose an independent quota function. Concurrent evaluations can observe the same incomplete history. Serializing all risk decisions was postponed. | [Accepted ownership](../decisions/transfer-evaluation.md#who-owns-enforcement). An advisory result cannot reserve money or quota. |
| Submission semantics | A confirmation-only intermediate design gave way to one submitted transfer. The adapter derives both perspectives. A blocked attempt can inform future risk. | [V1 domain](../domain/transfers.md). Submissions cannot reconstruct settlement or balances. |
| Evaluation | The upstream event is routed once. Rules declare their own dependencies. Missing inputs affect dependent rules, leaving independent matches usable. | [Recovered V2 direction](../technical-design/v2.md#routing-and-dependencies) and [V1 decision precedence](../technical-design/v1.md#combining-findings). |
| Timing and identity | The producer supplies event time with an offset. Distinct operations drive outgoing counts. Leg identity supports replay. These are different jobs. | [V1 contract](../risk-api-v1.md#transfer-history-features) and [V2 identity change](../domain/transfers.md#identity-across-versions). |

## Rejected or superseded alternatives

| Earlier position | Disposition and reason |
| --- | --- |
| Expose one risk request per analytical leg or distinguish request and confirmation in V1 | Superseded by one business submission. The adapter owns leg creation. Counting both lifecycle messages could duplicate activity. |
| Require Kafka, an inbox and progress checkpoints for initial ingestion | Excluded from the V2.0 sync scope. The owner selected direct API synchronization. The [asynchronous plan](6048a44/design/Z_Anti_Fraud_V1_Consistency_Plan.md) remains a later option despite its V1 filename. V1 itself reads preloaded history. |
| Identify a leg solely by direction or pack a leg number into an integer event ID | Replaced in the [router draft](6048a44/design/Z_Anti_Fraud_Risk_Router_Design_V2.md) by deterministic string identities. Multiple legs can share a direction. Numeric packing risks collisions and overflow. |
| Configure features independently on the router as well as on rules | Rejected to avoid inconsistent dependency paths. Route to rule IDs and derive the requested features from them. |
| Apply distinctness to a whole query group | Rejected because two legs may contribute one operation and two amounts. The [feature draft](6048a44/design/Z_Anti_Fraud_Feature_Service_Design_V2.md) scopes distinct keys to a count. D1 adds membership. D2 changes the old nullable-key restriction for counterparties. |
| Preserve three rules and the old `rules-v2` label | Superseded for baseline comparisons by the [seven-rule decision](../decisions/transfer-evaluation.md#rq2-comparison-baseline). Current V1 reports `rules-v3`. D3 adds an eighth rule only in the change experiment. |
| Use restart alone and omit version tracking | Retain startup loading as V2-A. V2-B tests live updates. D4 requires internal revision evidence in both arms. Persistent configuration history and an administration API remain separate proposals. |
| Require identical outcomes under every kind of failure | The review considered this alternative. D6 requires equivalence when healthy. D7 assesses partial failures separately because the available evidence can differ. |

## Proposals and limits of evidence

- **Feature and rule implementation.** JSON groups, generated SQL, native DRL, parameter maps and startup import into MySQL were discussed in detail. Treat the [consolidated draft](6048a44/design/Z_Anti_Fraud_End_to_End_Design_V2.md) as design evidence. Its illustrative interfaces, SQL and configuration syntax need review against D1–D7. Stateful temporal sequences were postponed until at least V3, subject to evaluation.
- **Financial integration.** Earlier wallet discussions explored holds, ledger posting and completion. Ledger retry proposals included a fresh reply identifier per persisted reply and an inbox alternative. Neither changes upstream event identity on a risk retry. Wallet reservations and business quota reservations have different owners. No evidence of live integration was established.
- **Data and models.** Dataset surveys and [sample provenance](6048a44/Z_Anti_Fraud_Dataset_Descriptions_10/samples/PROVENANCE.md) support exploration. Synthetic policy outcomes cannot serve as confirmed fraud labels. Dataset suitability, permissions and outcome linkage still need review before RQ3 or RQ4. Model, graph and feedback ideas remain proposals.
- **Implementation and measurement.** The [V1 index](../implementation-index/v1.md) identifies code and tests. An earlier report described 200 successful fixture cases. Its original result CSV was unavailable for this review. The [two timed runs](../research/evaluation.md#distinguishing-the-two-runs) used different intervals. Only the later result has matching local raw evidence. No V2 results were found.

## Questions for the owner

1. **Event identity across sources.** The [V1 request contract](../risk-api-v1.md#example-request) requires globally unique event IDs. The [V2 draft](6048a44/design/Z_Anti_Fraud_End_to_End_Design_V2.md#21-identity-and-activity-storage) permits the same ID under different sources while retaining the evaluation URL. Should global uniqueness remain a caller obligation, or should the public contract explicitly allow source-scoped IDs? Test two sources using the same ID before relying on either interpretation. V1 remains unchanged.
2. **Historical run provenance.** Can a build revision and environment record be tied to the saved run? Until then, report it as an observation. Establish a fresh controlled baseline for any comparative claim.

The three [deferred architecture questions](../decisions/transfer-evaluation.md#deferred-architecture-questions) remain separate. Restore missing evidence only where it could change a conclusion. Record any newly confirmed replacement in the owning page.
