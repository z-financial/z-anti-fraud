# Transfer evaluation decisions

**D** means **decision**, **Q** means **open question**, and **RQ** means **research question**. Each series has its own numbering. Matching numbers do not imply a connection. Decision D5 specifies what to measure. Question Q5 asks how to time overlapping stages.

## Who owns enforcement

<!-- SUMMARY:START -->
> **Summary**
>
> **Accepted in the 6 November 2026 decision.** Z-Anti-Fraud evaluates suspicious behavior. Z-Exchange owns execution and mandatory limits. A dedicated quota service would use authoritative transactional state for reservations and releases. An analytical history read can lag concurrent submissions, so a clear risk recommendation cannot guarantee quota availability. The decision establishes ownership. It does not show that live integration has been delivered.
<!-- SUMMARY:END -->

[Original decision and rationale](../archive/6048a44/design/z-exchange-quota-antifraud-boundary.md) · [Current product scope](../product/transfer-risk.md)

## ClickHouse or MongoDB for V1 history

<!-- SUMMARY:START -->
> **Summary**
>
> **Implemented in V1 · Rationale reconstructed from the 2026 record.** The owner expected frequent sums and distinct counts over a large, growing event history. Advisory checks could tolerate some delay. ClickHouse fits that workload. MongoDB could also serve indexed account queries and simplify a deployment that needed durable decision and retry records. V1 reads preloaded history and stores no decisions. Demo 1 measured only the ClickHouse path.
<!-- SUMMARY:END -->

### What the owner established

In October 2026 the owner described events as statistical inputs and prioritized high read and write throughput and complex aggregates. On 6 November the owner expected aggregations to be more frequent than latest-record lookups. Examples included counts, distinct counts and sums over a time range, possibly grouped by type. The Feature Service would calculate features on demand. These were workload assumptions. A last login and an hourly sum were examples outside the eventual V1 transfer rules.

The [6 November ownership decision](../archive/6048a44/design/z-exchange-quota-antifraud-boundary.md) names ClickHouse for history and places mandatory limits with a transactional quota service. The owner accepted some history lag for advisory checks. Two concurrent requests can therefore miss each other. On 9–10 November the owner requested ClickHouse integration and proposed indexing by account and event time. [The first Feature Service implementation](https://github.com/z-financial/z-anti-fraud/commit/106f882878428cf485bf01f0c62b1a31713afa6a) used that index for 24-hour outgoing totals. The [seven-day and counterparty checks](#why-the-earlier-documents-differ) came later.

### How the alternatives fit

The [6–7 November comparison](../archive/6048a44/design-evaluation-v1.md#5-mongodb-versus-clickhouse) assessed both stores. It left the choice conditional. The following explains the fit in light of the delivered V1 scope.

- **ClickHouse.** An append-heavy history and repeated aggregation favor reading selected columns for an account and time range. The [V1 query](../technical-design/v1.md#how-v1-reads-transfer-history) combines several calculations in one statement. Batching many small writes could reduce ingestion overhead, but waiting for a batch can delay visibility. V1 preloads rows externally, so evaluation exercises neither live ingestion nor its freshness trade-off.
- **MongoDB.** A compound index could serve the same selective account and time windows. Unique keys and conditional updates could also keep retry state and decision records in one deployment. V1 creates a fresh evaluation on retry and has no durable decision store. Adding a second store would introduce delivery and recovery work. ClickHouse history deduplication alone cannot replay an earlier decision.

The record establishes the workload and the selection. It leaves the owner's final weighting of the alternatives, expected write rate and acceptable lag unquantified. [Demo 1](../research/evaluation.md#what-demo-1-established) measured sequential requests against one million fixed rows. A performance comparison would need equivalent queries, account distributions, concurrent writes, visibility requirements and retry semantics on both stores. No such result was found.

## RQ2 comparison baseline

<!-- SUMMARY:START -->
> **Summary**
>
> **Confirmed research design · V2 planned.** Compare three configurations with the same seven V1 transfer rules. V1 runs Java rules with thresholds loaded at startup. V2-A loads configurable features and Drools rules at startup. V2-B adds live activation. Comparing V1 with V2-A isolates the work of changing a policy. Comparing V2-A with V2-B measures the effect of removing the restart.
>
> Retain the nullable counterparty field and V1 counting behavior. Require equivalent behavior with healthy dependencies before introducing the eighth rule. Compare partial failures separately because V2 may retain usable evidence when one query fails.
<!-- SUMMARY:END -->

### Why the earlier documents differ

- The [13 November draft](../archive/6048a44/design/Z_Anti_Fraud_End_to_End_Design_V2.md) at [`4624ae4`](https://github.com/z-financial/z-anti-fraud/commit/4624ae49a6036535294d14cbbfbbdb2d3069d842) covered the three rules in V1 at that time.
- On 26 November, [`541242d`](https://github.com/z-financial/z-anti-fraud/commit/541242df1f7f5d922836c5f3aec01c5e9b1fd1f8) added seven-day outgoing amount and operation-count rules, two distinct-counterparty rules and the nullable counterparty column. The [seven-rule contract](../risk-api-v1.md#transfer-rules) supersedes the earlier subset for comparisons.
- The [V2 presentation](../archive/6048a44/anti_fraud_diagrams/Anti_Fraud_Supervisor_Presentation_V2_0.md) describes live updates on page 6. Its presenter notes call for migrating the full current policy, including the added rules. The [startup design](../archive/6048a44/design/Z_Anti_Fraud_End_to_End_Design_V2.md#5-startup-and-mysql-configuration-storage) remains useful for V2-A. V2-B tests the live-update proposal.

See the [experiment plan](../research/evaluation.md#measuring-policy-changes) and [technical design](../technical-design/v2.md#when-configuration-takes-effect).

## December review decisions

<!-- SUMMARY:START -->
> **Summary**
>
> **Decisions D1–D7 · Confirmed by the project owner on 29 December 2026 · Planned for V2.** Support configurable historical membership checks and ignore unknown counterparty IDs in distinct counts. Use an internal revision to verify that each request sees one configuration. For the adaptability study, add a rule that blocks the ninth outgoing transfer in ten minutes. Measure each stage of the change and the total time to verified behavior. Compare healthy runs separately from partial failures.
<!-- SUMMARY:END -->

The independent review approved the documentation at `4b0e675`. The following decisions came **after** that revision. They settle the two earlier review questions at the level of behavior and research design. No V2 interface, syntax, implementation or measurement was accepted as part of this review.

| ID | Agreed direction | Rationale and effect |
| --- | --- | --- |
| D1 | Support configurable [`EXISTS`](../technical-design/v2.md#counterparty-compatibility) over eligible history. | A count cannot distinguish an existing recipient from a new one. Extend the earlier aggregate-only design. |
| D2 | Retain nullable counterparty IDs. Exclude unknown IDs from distinct counts. | Preserve V1 behavior. Replace the old blanket ban on nullable distinct keys for this use case only. |
| D3 | Add the [ninth outgoing transfer in ten minutes](../research/evaluation.md#measuring-policy-changes) as the RQ2 change. | A new window exercises a feature, a rule and routing. A threshold change alone is already configurable in V1. |
| D4 | Track an internal [configuration revision](../technical-design/v2.md#when-configuration-takes-effect). | Verify one snapshot per evaluation even when several revisions share the same decision policy. |
| D5 | Measure [editing, validation, build, activation and total time](../research/evaluation.md#change-timing) separately. | Distinguish the effort of changing a policy from the delay in making it effective. |
| D6 | Require [healthy baseline equivalence](../research/evaluation.md#healthy-baseline) across V1, V2-A and V2-B. | A faster change is meaningful only if the starting policies agree. |
| D7 | Run [partial query failures](../research/evaluation.md#resilience) as a separate resilience experiment. | Different query groupings can leave different evidence available. Preserve and explain differences. |

## V2 activity naming

<!-- SUMMARY:START -->
> **Summary**
>
> **D8 · Confirmed by the project owner on 2 January 2027 for V2 design only.** Use `ActivityModel`, `ActivityPayload` and `ActivityType` for derived records. Keep `TransferLeg` as the transfer activity payload. Reserve `eventId` and `eventType` for the upstream occurrence and use `activityId` and `activityType` for its projections. V1 stays unchanged. Q6 remains open.
<!-- SUMMARY:END -->

### Why the names changed

At `74d79b2`, the V1 [business event](../../src/main/java/com/example/zantifraud/event/model/EventModel.java) uses `eventId` for the submission. The [derived record](../../src/main/java/com/example/zantifraud/event/model/FeatureEvent.java) calls that same value `sourceEventId` and reuses `eventId` for the leg. The meaning of `eventType` also shifts from the business event to the leg direction. A reader tracing a retry or history exclusion has to know which model owns the field.

The [earlier V2 identity proposal](../archive/6048a44/design/Z_Anti_Fraud_End_to_End_Design_V2.md#21-identity-and-activity-storage) already distinguished event and activity fields. Its [component examples](../archive/6048a44/design/Z_Anti_Fraud_End_to_End_Design_V2.md#6-component-interfaces) still used `FeatureEvent` and `FeaturePayload`. D8 adopts the field distinction and replaces those model names in the maintained [V2 design](../technical-design/v2.md#events-activities-and-features).

### Why ActivityModel

`Leg` describes a transfer well, so the transfer payload keeps the name `TransferLeg`. A generic record may also describe other kinds of behavior. `ActivityModel` pairs with `EventModel` and makes the projection explicit. `FeatureActivity` would tie the record to one consumer and blur the distinction between recorded behavior and a calculated measurement. The same activities could later support graph analysis or model training. Neither use is part of this decision.

The [V1 contract](../risk-api-v1.md) and implementation remain the comparison baseline. The [adapter tests](../../src/test/java/com/example/zantifraud/event/mapping/TransferEventAdapterTest.java) illustrate the existing distinction for retries and self-transfers. D8 authorizes no schema migration or new API. Whether two producers may reuse the same `eventId` is still [Q6](../domain/transfers.md#identity-across-versions).

## MySQL Inbox after V2.0

<!-- SUMMARY:START -->
> **Summary**
>
> **D9 · Confirmed by the project owner on 2 January 2027 · Unimplemented.** Defer the MySQL event Inbox so V2.0 can focus on the Feature Service, Rule Engine and their configuration. A later release must introduce the Inbox. The release and design remain open. This decision leaves the choice of transport separate.
<!-- SUMMARY:END -->

### Why defer the Inbox

The [earlier design](../archive/6048a44/design/ClickHouse_Deduplication_Design_V1.md#3-architecture) put a MySQL Inbox behind the sync API. It could compare a retry with the accepted payload and reject conflicting content. It also required durable admission, a worker to deliver accepted events to ClickHouse and recovery when delivery was uncertain. Acknowledging admission alone could not tell a caller when a feature query would see the event.

The owner chose to keep V2.0 simple so the team can concentrate on configuring features and rules, validating their dependencies and evaluating them together. The [direct write design](../technical-design/v2.md#event-synchronization) leaves retry and payload consistency with the producer. This reduces the ingestion work in V2.0 at the cost of independent conflict detection. MySQL remains part of the [configuration proposal](../archive/6048a44/design/Z_Anti_Fraud_End_to_End_Design_V2.md#5-startup-and-mysql-configuration-storage).

### What changed and what remains open

On 12 November 2026 the owner explicitly excluded the Inbox and Kafka from V2.0. The [13 November design](../archive/6048a44/design/Z_Anti_Fraud_End_to_End_Design_V2.md#22-write-acknowledgment-and-retries) records the resulting write path. The simplicity rationale comes from the owner's January clarification. The November record establishes scope alone. An HTTP API can write to an Inbox, so the original reason for preferring HTTP over Kafka remains unverified.

The owner requires a MySQL Inbox after V2.0. When scheduling that work, decide how to detect conflicting retries, recover interrupted deliveries and establish when data is visible to readers. The earlier worker design is one option. D9 selects neither a delivery mechanism nor an identity key. [Q6](../domain/transfers.md#identity-across-versions) remains open.

## Deferred architecture questions

<!-- SUMMARY:START -->
> **Summary**
>
> **Questions Q1–Q6 · Deferred by the project owner.** The first three questions concern current-event access, ownership of projected values and configuration limits. The next three concern concurrent history reads, overlapping measurement intervals and event identity across producers. Decisions D1–D7 remain confirmed. The review suggestions below are proposals. None of these questions blocks the documentation merge.
<!-- SUMMARY:END -->

On 30 December 2026 the owner kept all six questions open pending historical reconciliation and the [knowledge completeness review](../planning/review-handoff.md). The owner and reviewer will set the order together afterwards. The reviewer suggested starting with Q6 because it affects multiple contracts. No priority order was adopted.

| ID | Question | Why it remains open |
| --- | --- | --- |
| Q1 | How should the Feature Service access current-event fields as query parameters? | Membership needs a comparison value such as the recipient. Passing the full event couples queries to payloads. Passing only selected values requires a binding and validation contract. |
| Q2 | Which component calculates projected values? | V1 mixes responsibilities. The Feature Service adjusts counterparty counts and the Rule Engine adds the current amount and operation. Returning observations aids reuse. Central projection can prevent inconsistent or duplicate increments. |
| Q3 | Where does configuration end and Java begin? | More operators can shorten policy changes, but a general expression language adds type checking, validation and execution complexity. Review which changes justify new capabilities before fixing the language. |
| Q4 | How should [related historical reads](../technical-design/v2.md#concurrent-counterparty-observations) stay consistent during writes? | A configuration revision can remain constant while the visible history changes. A shared statement is the reviewer's initial proposal. |
| Q5 | How should [timing intervals](../research/evaluation.md#change-timing) be defined when stages overlap? | D5 requires five measurements. Starting activation at acceptance or at deployment can produce different answers for the same change. |
| Q6 | Should [event IDs](../domain/transfers.md#identity-across-versions) be globally unique or unique per source? | The V1 contract and historical V2 draft differ. Generator domains alone cannot settle the public identity contract. |

When a decision changes, record the affected version, rationale and scope of replacement using the [decision template](../../workflow/templates/decision.md).
