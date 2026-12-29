# Transfer evaluation decisions

## Who owns enforcement

<!-- SUMMARY:START -->
**Accepted in the 6 November 2026 decision.** Z-Anti-Fraud evaluates suspicious behavior. Z-Exchange owns execution and mandatory limits. A dedicated quota service would use authoritative transactional state for reservations and releases. An analytical history read can lag concurrent submissions, so a clear risk recommendation cannot guarantee quota availability. The decision establishes ownership. It does not show that live integration has been delivered.
<!-- SUMMARY:END -->

[Original decision and rationale](../archive/6048a44/design/z-exchange-quota-antifraud-boundary.md) · [Current product scope](../product/transfer-risk.md)

## RQ2 comparison baseline

<!-- SUMMARY:START -->
**Confirmed research design · V2 planned.** Compare three configurations with the same seven V1 transfer rules. V1 runs Java rules with thresholds loaded at startup. V2-A loads configurable features and Drools rules at startup. V2-B adds live activation. Comparing V1 with V2-A isolates the work of changing a policy. Comparing V2-A with V2-B measures the effect of removing the restart.

Retain the nullable counterparty field and V1 counting behavior. Require equivalent behavior with healthy dependencies before introducing the eighth rule. Compare partial failures separately because V2 may retain usable evidence when one query fails.
<!-- SUMMARY:END -->

### Why the earlier documents differ

- The [13 November draft](../archive/6048a44/design/Z_Anti_Fraud_End_to_End_Design_V2.md) at [`4624ae4`](https://github.com/z-financial/z-anti-fraud/commit/4624ae49a6036535294d14cbbfbbdb2d3069d842) covered the three rules in V1 at that time.
- On 26 November, [`541242d`](https://github.com/z-financial/z-anti-fraud/commit/541242df1f7f5d922836c5f3aec01c5e9b1fd1f8) added seven-day outgoing amount and operation-count rules, two distinct-counterparty rules and the nullable counterparty column. The [seven-rule contract](../risk-api-v1.md#transfer-rules) supersedes the earlier subset for comparisons.
- The [V2 presentation](../archive/6048a44/anti_fraud_diagrams/Anti_Fraud_Supervisor_Presentation_V2_0.md) describes live updates on page 6. Its presenter notes call for migrating the full current policy, including the added rules. The [startup design](../archive/6048a44/design/Z_Anti_Fraud_End_to_End_Design_V2.md#5-startup-and-mysql-configuration-storage) remains useful for V2-A. V2-B tests the live-update proposal.

See the [experiment plan](../research/evaluation.md#measuring-policy-changes) and [technical design](../technical-design/v2.md#when-configuration-takes-effect).

## December review decisions

<!-- SUMMARY:START -->
**Confirmed by the project owner on 29 December 2026 · Planned for V2.** Support configurable historical membership checks and ignore unknown counterparty IDs in distinct counts. Use an internal revision to verify that each request sees one configuration. For the adaptability study, add a rule that blocks the ninth outgoing transfer in ten minutes. Measure each stage of the change and the total time to verified behavior. Compare healthy runs separately from partial failures.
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

## Deferred architecture questions

<!-- SUMMARY:START -->
**Q1–Q3 · Deferred.** The owner postponed decisions on current-event parameters, ownership of projected values and the boundary between configuration and Java. Revisit them after historical reconciliation and independent review. The membership requirement establishes the behavior while leaving these interfaces open.
<!-- SUMMARY:END -->

Check the [historical reconciliation](../archive/reconciliation.md) and [independent review](../planning/review-handoff.md) before resuming design with the project owner.

| ID | Question | Why it remains open |
| --- | --- | --- |
| Q1 | How should the Feature Service access current-event fields as query parameters? | Membership needs a comparison value such as the recipient. Passing the full event couples queries to payloads. Passing only selected values requires a binding and validation contract. |
| Q2 | Which component calculates projected values? | V1 mixes responsibilities. The Feature Service adjusts counterparty counts and the Rule Engine adds the current amount and operation. Returning observations aids reuse. Central projection can prevent inconsistent or duplicate increments. |
| Q3 | Where does configuration end and Java begin? | More operators can shorten policy changes, but a general expression language adds type checking, validation and execution complexity. Review which changes justify new capabilities before fixing the language. |

Revisit D1–D7 only if new evidence changes their assumptions. Record any replacement with its scope, rationale and date using the [decision template](../../workflow/templates/decision.md).
