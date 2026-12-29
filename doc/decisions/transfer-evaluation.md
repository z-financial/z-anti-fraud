# Transfer evaluation decisions

## Who owns enforcement

<!-- SUMMARY:START -->
**Accepted in the 6 November 2026 decision.** Z-Anti-Fraud evaluates suspicious behavior. Z-Exchange owns execution and mandatory limits. A dedicated quota service would use authoritative transactional state for reservations and releases. An analytical history read can lag concurrent submissions, so a clear risk recommendation cannot guarantee quota availability. The decision establishes ownership. It does not show that live integration has been delivered.
<!-- SUMMARY:END -->

[Original decision and rationale](../archive/6048a44/design/z-exchange-quota-antifraud-boundary.md) · [Current product scope](../product/transfer-risk.md)

## RQ2 comparison baseline

<!-- SUMMARY:START -->
**Confirmed research design · V2 planned.** Compare three configurations with the same seven V1 transfer rules. V1 runs Java rules with thresholds loaded at startup. V2-A loads configurable features and Drools rules at startup. V2-B adds live activation. Comparing V1 with V2-A isolates the work of changing a policy. Comparing V2-A with V2-B measures the effect of removing the restart.

Retain the nullable counterparty field and V1 counting behavior. Both V2 configurations must demonstrate equivalent results before the change experiment. The design for configurable distinct counts remains open.
<!-- SUMMARY:END -->

### Why the earlier documents differ

- The [13 November draft](../archive/6048a44/design/Z_Anti_Fraud_End_to_End_Design_V2.md) at [`4624ae4`](https://github.com/z-financial/z-anti-fraud/commit/4624ae49a6036535294d14cbbfbbdb2d3069d842) covered the three rules in V1 at that time.
- On 26 November, [`541242d`](https://github.com/z-financial/z-anti-fraud/commit/541242df1f7f5d922836c5f3aec01c5e9b1fd1f8) added seven-day outgoing amount and operation-count rules, two distinct-counterparty rules and the nullable counterparty column. The [seven-rule contract](../risk-api-v1.md#transfer-rules) supersedes the earlier subset for comparisons.
- The [V2 presentation](../archive/6048a44/anti_fraud_diagrams/Anti_Fraud_Supervisor_Presentation_V2_0.md) describes live updates on page 6. Its presenter notes call for migrating the full current policy, including the added rules. The [startup design](../archive/6048a44/design/Z_Anti_Fraud_End_to_End_Design_V2.md#5-startup-and-mysql-configuration-storage) remains useful for V2-A. V2-B tests the live-update proposal.

See the [experiment plan](../research/evaluation.md#measuring-policy-changes) and [technical design](../technical-design/v2.md#when-configuration-takes-effect).

## Open choices

Neither question blocks the knowledge-base merge. Both remain open for V2.

| Question | Evidence | When to decide |
| --- | --- | --- |
| How should configurable features represent nullable distinct keys and current-event membership? | [Counterparty acceptance cases](../technical-design/v2.md#counterparty-compatibility) | Resolve before implementing the two distinct-count rules. |
| Should the RQ2 experiment flag the ninth transfer in ten minutes? | [Proposed burst rule](../research/evaluation.md#measuring-policy-changes) | Choose the policy and acceptance criteria before timing the experiment. |

Use the [decision template](../../workflow/templates/decision.md) when a choice is resolved. Preserve alternatives and identify exactly which older claim it replaces.
