# Transfer evaluation decisions

## Who owns enforcement

<!-- SUMMARY:START -->
**Accepted in the 6 November 2026 decision.** Z-Anti-Fraud evaluates suspicious behavior. Z-Exchange owns execution and mandatory limits. A dedicated quota service would use authoritative transactional state for reservations and releases. An analytical history read can lag concurrent submissions, so a clear risk recommendation cannot guarantee quota availability. The decision establishes ownership. It does not show that live integration has been delivered.
<!-- SUMMARY:END -->

[Original decision and rationale](../archive/6048a44/design/z-exchange-quota-antifraud-boundary.md) · [Current product scope](../product/transfer-risk.md)

## Open choices

| Question for the project owner | Evidence | Consequence |
| --- | --- | --- |
| Must V2 activate a policy during operation? | [Competing designs](../technical-design/v2.md#when-configuration-takes-effect) | Determines implementation scope and the RQ2 experiment. |
| Which rules must V2 preserve for the baseline? | [Seven V1 rules](../risk-api-v1.md#transfer-rules) and [three-rule draft](../archive/6048a44/design/Z_Anti_Fraud_End_to_End_Design_V2.md) | Agreement rates require comparable policies. |

Use the [decision template](../../workflow/templates/decision.md) when a choice is resolved. Preserve alternatives and identify exactly which older claim it replaces.
