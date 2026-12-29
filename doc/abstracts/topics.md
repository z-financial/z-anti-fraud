# Topic abstracts

Generated from the linked documents. Follow a heading for details. Edit the source topic to change its abstract.

## [Who owns enforcement](../decisions/transfer-evaluation.md#who-owns-enforcement)

**Accepted in the 6 November 2026 decision.** Z-Anti-Fraud evaluates suspicious behavior. Z-Exchange owns execution and mandatory limits. A dedicated quota service would use authoritative transactional state for reservations and releases. An analytical history read can lag concurrent submissions, so a clear risk recommendation cannot guarantee quota availability. The decision establishes ownership. It does not show that live integration has been delivered.

## [RQ2 comparison baseline](../decisions/transfer-evaluation.md#rq2-comparison-baseline)

**Confirmed research design · V2 planned.** Compare three configurations with the same seven V1 transfer rules. V1 runs Java rules with thresholds loaded at startup. V2-A loads configurable features and Drools rules at startup. V2-B adds live activation. Comparing V1 with V2-A isolates the work of changing a policy. Comparing V2-A with V2-B measures the effect of removing the restart.

Retain the nullable counterparty field and V1 counting behavior. Both V2 configurations must demonstrate equivalent results before the change experiment. The design for configurable distinct counts remains open.

## [Identity and history](../domain/transfers.md#identity-and-history)

**V1 · Implemented.** A submitted transfer is one event with two account perspectives. The sender supplies the history used in evaluation. Prior submissions can include blocked attempts. Account history therefore cannot establish a settled balance. The current event is excluded from historical rows and included once where appropriate in the evaluation.

Amounts are positive integers in upstream units. Windows end at the event timestamp, excluding that instant. V1 aggregates raw amounts across currencies without conversion. Comparing those totals economically requires compatible units.

## [What the caller can decide](../product/transfer-risk.md#what-the-caller-can-decide)

**V1 · Implemented.** A business service submits a transfer for a risk recommendation. A violation produces `BLOCK` even if other checks lack evidence. `ALLOW` requires at least one applicable rule and a complete set of clear findings. Otherwise the evaluator returns `UNAVAILABLE` without a recommendation. The caller owns execution and its response to an outage.

The amount alone can establish a violation. If the history lookup fails and the amount is within its limit, the evaluator cannot clear the transfer. Treating a failed lookup as empty history would hide activity that could change the decision.

## [What Demo 1 established](../research/evaluation.md#what-demo-1-established)

**Reported measurement · 26 November 2026.** A local Docker run evaluated 10,000 sequential requests after 500 warm-ups against one million fixed history rows. Throughput was 47.54 requests per second and client p95 was 24.144 ms. All measured requests returned HTTP 200. The exercise measured a single-client V1 workload. It gives no estimate of fraud accuracy, concurrent capacity or V2 improvement. The exact build used for the run remains unverified.

## [Evaluation sequence](../technical-design/v1.md#evaluation-sequence)

**Implemented at `6048a44`.** The synchronous endpoint validates the event, derives two legs and queries the sender’s preloaded ClickHouse history once. V1 leaves event storage to an external process. Calling the evaluation endpoint repeatedly does not grow the history.

Six rolling checks use historical features. A seventh compares the current transfer with a single-amount limit using strict greater-than. A query failure makes the six checks unavailable. A match from the independent check can still produce a completed block. The policy returns one recommendation or reports that no recommendation is available.

## [Configurable evaluation](../technical-design/v2.md#configurable-evaluation)

**Proposed.** The router selects rules by event type. A coordinator collects their feature dependencies, retrieves the required aggregates and evaluates Drools rules against one consistent configuration. The decision policy combines the findings. The intended benefit is lower effort to change a supported policy. Performance and detection gains still require measurement.

Both V2 configurations must reproduce all seven V1 rules with the same thresholds, units, history and decision policy. Two rules depend on whether a counterparty has already appeared in the window. A historical count alone cannot answer that question.

## [Counterparty compatibility](../technical-design/v2.md#counterparty-compatibility)

**Required behavior · Feature design open.** Preserve nullable counterparty IDs in stored history. Count distinct known recipients and incoming sources separately for the sender over 24 hours. Include the current recipient once. Only a self-transfer can add the sender as an incoming source, and only if absent. A failed history read leaves both counts unavailable.

## [When configuration takes effect](../technical-design/v2.md#when-configuration-takes-effect)

**Confirmed for RQ2 · V2 planned.** V2-A loads configurable features and Drools rules at startup. A change requires a restart. V2-B activates a validated configuration while serving requests. The proposed design keeps each in-flight request on its original snapshot and leaves the active configuration intact if validation fails.

## [Event synchronization](../technical-design/v2.md#event-synchronization)

**Proposed.** A separate sync call writes submitted activity, including blocked attempts, to ClickHouse. Evaluation accounts for the current event once. A caller relying on an earlier transfer waits for that transfer’s sync acknowledgment. The proposed retry contract requires stable identity and unchanged data. V1 has no such write endpoint.
