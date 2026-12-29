# Topic abstracts

Generated from the linked documents. Follow a heading for details. Edit the source topic to change its abstract.

## [Who owns enforcement](../decisions/transfer-evaluation.md#who-owns-enforcement)

**Accepted in the 6 November 2026 decision.** Z-Anti-Fraud evaluates suspicious behavior. Z-Exchange owns execution and mandatory limits. A dedicated quota service would use authoritative transactional state for reservations and releases. An analytical history read can lag concurrent submissions, so a clear risk recommendation cannot guarantee quota availability. The decision establishes ownership. It does not show that live integration has been delivered.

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

The original draft assumes three transfer rules. The current V1 baseline contains seven. A fair comparison must identify the same rules, thresholds, units and history on both sides before results can be interpreted.

## [When configuration takes effect](../technical-design/v2.md#when-configuration-takes-effect)

**Open.** The technical draft validates local definitions at startup and stores the configuration in MySQL. Changes take effect after restart. The presentation proposes activating a validated snapshot during operation. In-flight requests keep the prior snapshot. Invalid updates leave the working configuration intact. The project owner needs to decide whether the first experiment must demonstrate uninterrupted activation.

## [Event synchronization](../technical-design/v2.md#event-synchronization)

**Proposed.** A separate sync call writes submitted activity, including blocked attempts, to ClickHouse. Evaluation accounts for the current event once. A caller relying on an earlier transfer waits for that transfer’s sync acknowledgment. The proposed retry contract requires stable identity and unchanged data. V1 has no such write endpoint.
