# Topic abstracts

Generated from the linked documents. Follow a heading for details. Edit the source topic to change its abstract.

## [Who owns enforcement](../decisions/transfer-evaluation.md#who-owns-enforcement)

**Accepted in the 6 November 2026 decision.** Z-Anti-Fraud evaluates suspicious behavior. Z-Exchange owns execution and mandatory limits. A dedicated quota service would use authoritative transactional state for reservations and releases. An analytical history read can lag concurrent submissions, so a clear risk recommendation cannot guarantee quota availability. The decision establishes ownership. It does not show that live integration has been delivered.

## [ClickHouse or MongoDB for V1 history](../decisions/transfer-evaluation.md#clickhouse-or-mongodb-for-v1-history)

**Implemented in V1 · Rationale reconstructed from the 2026 record.** The owner expected frequent sums and distinct counts over a large, growing event history. Advisory checks could tolerate some delay. ClickHouse fits that workload. MongoDB could also serve indexed account queries and simplify a deployment that needed durable decision and retry records. V1 reads preloaded history and stores no decisions. Demo 1 measured only the ClickHouse path.

## [RQ2 comparison baseline](../decisions/transfer-evaluation.md#rq2-comparison-baseline)

**Confirmed research design · V2 planned.** Compare three configurations with the same seven V1 transfer rules. V1 runs Java rules with thresholds loaded at startup. V2-A loads configurable features and Drools rules at startup. V2-B adds live activation. Comparing V1 with V2-A isolates the work of changing a policy. Comparing V2-A with V2-B measures the effect of removing the restart.

Retain the nullable counterparty field and V1 counting behavior. Require equivalent behavior with healthy dependencies before introducing the eighth rule. Compare partial failures separately because V2 may retain usable evidence when one query fails.

## [December review decisions](../decisions/transfer-evaluation.md#december-review-decisions)

**Decisions D1–D7 · Confirmed by the project owner on 29 December 2026 · Planned for V2.** Support configurable historical membership checks and ignore unknown counterparty IDs in distinct counts. Use an internal revision to verify that each request sees one configuration. For the adaptability study, add a rule that blocks the ninth outgoing transfer in ten minutes. Measure each stage of the change and the total time to verified behavior. Compare healthy runs separately from partial failures.

## [V2 activity naming](../decisions/transfer-evaluation.md#v2-activity-naming)

**D8 · Confirmed by the project owner on 2 January 2027 for V2 design only.** Use `ActivityModel`, `ActivityPayload` and `ActivityType` for derived records. Keep `TransferLeg` as the transfer activity payload. Reserve `eventId` and `eventType` for the upstream occurrence and use `activityId` and `activityType` for its projections. V1 stays unchanged. Q6 remains open.

## [MySQL Inbox after V2.0](../decisions/transfer-evaluation.md#mysql-inbox-after-v20)

**D9 · Confirmed by the project owner on 2 January 2027 · Unimplemented.** Defer the MySQL event Inbox so V2.0 can focus on the Feature Service, Rule Engine and their configuration. A later release must introduce the Inbox. The release and design remain open. This decision leaves the choice of transport separate.

## [Deferred architecture questions](../decisions/transfer-evaluation.md#deferred-architecture-questions)

**Questions Q1–Q6 · Deferred by the project owner.** The first three questions concern current-event access, ownership of projected values and configuration limits. The next three concern concurrent history reads, overlapping measurement intervals and event identity across producers. Decisions D1–D7 remain confirmed. The review suggestions below are proposals. None of these questions blocks the documentation merge.

## [Identity and history](../domain/transfers.md#identity-and-history)

**V1 · Implemented.** A submitted transfer is one event with two account perspectives. The sender supplies the history used in evaluation. Prior submissions can include blocked attempts. Account history therefore cannot establish a settled balance. The current event is excluded from historical rows and included once where appropriate in the evaluation.

Amounts are positive integers in upstream units. Windows end at the event timestamp, excluding that instant. V1 aggregates raw amounts across currencies without conversion. Comparing those totals economically requires compatible units.

## [Identity across versions](../domain/transfers.md#identity-across-versions)

**Question Q6 · Deferred.** V1 requires globally unique event IDs. The historical V2 draft identifies an event by producer and event ID. The reviewer proposes using that pair internally while retaining V1's public requirement until a contract decision. A generator can coordinate workers within one ID domain while unrelated domains still issue the same number.

## [What the caller can decide](../product/transfer-risk.md#what-the-caller-can-decide)

**V1 · Implemented.** A business service submits a transfer for a risk recommendation. A violation produces `BLOCK` even if other checks lack evidence. `ALLOW` requires at least one applicable rule and a complete set of clear findings. Otherwise the evaluator returns `UNAVAILABLE` without a recommendation. The caller owns execution and its response to an outage.

The amount alone can establish a violation. If the history lookup fails and the amount is within its limit, the evaluator cannot clear the transfer. Treating a failed lookup as empty history would hide activity that could change the decision.

## [Research-only burst policy](../product/transfer-risk.md#research-only-burst-policy)

**Decision D3 · Confirmed experiment, unimplemented.** Add a rule for more than eight outgoing transfers by one sender in ten minutes. Include the current submission exactly once. With the seven baseline rules clear, the eighth passes and the ninth produces a block recommendation. The caller retains responsibility for execution. The shipped V1 policy still has seven rules.

## [What Demo 1 established](../research/evaluation.md#what-demo-1-established)

**Reported measurement · 26 November 2026.** A local Docker run evaluated 10,000 sequential requests after 500 warm-ups against one million fixed history rows. Throughput was 47.54 requests per second and client p95 was 24.144 ms. All measured requests returned HTTP 200. The exercise measured a single-client V1 workload. It gives no estimate of fraud accuracy, concurrent capacity or V2 improvement. The exact build used for the run remains unverified.

## [Measuring policy changes](../research/evaluation.md#measuring-policy-changes)

**Research question RQ2 · Decisions D3–D6 confirmed, experiments pending.** Start with equivalent healthy behavior on all seven rules. Then add an eighth rule that blocks the ninth outgoing transfer by the same sender within ten minutes. Compare V1 with V2-A to assess configurable policy changes and V2-A with V2-B to assess live activation. Record editing, validation, build, activation and total time independently. Verify the changed outcome and the configuration used by each evaluation.

## [Change timing](../research/evaluation.md#change-timing)

**Decision D5 · Confirmed | Question Q5 · Deferred** Record editing, validation, build, activation and total change time separately. The reviewer proposes timestamping each interval, measuring activation from deployment or publication, and measuring total time directly through the first verified changed decision. Overlap can make the sum of stage durations misleading.

## [Resilience](../research/evaluation.md#resilience)

**Decision D7 · Confirmed, separate experiment pending.** A failed V1 history query removes all six history features. Independent V2 groups could retain enough evidence to block. Test partial loss separately from healthy equivalence. Record which observations survived and how they affected the decision.

## [Evaluation sequence](../technical-design/v1.md#evaluation-sequence)

**Implemented at `6048a44`.** The synchronous endpoint validates the event, derives two legs and queries the sender’s preloaded ClickHouse history once. V1 leaves event storage to an external process. Calling the evaluation endpoint repeatedly does not grow the history.

Six rolling checks use historical features. A seventh compares the current transfer with a single-amount limit using strict greater-than. A failed query or an out-of-range aggregate makes the six checks unavailable. A match from the independent check can still produce a completed block. The policy returns one recommendation or reports that no recommendation is available.

## [How V1 reads transfer history](../technical-design/v1.md#how-v1-reads-transfer-history)

**Implemented in V1.** One ClickHouse statement reads seven days for the sender and calculates both seven-day and 24-hour observations. Account and time narrow the search. The full sorting key includes the leg ID so simultaneous transfers stay distinct. With immutable keys and payloads, `FINAL` counts a redelivered leg once before aggregation. It cannot detect conflicting payloads.

## [Configurable evaluation](../technical-design/v2.md#configurable-evaluation)

**Proposed.** The router selects rules by event type. A coordinator collects their feature dependencies, retrieves the required aggregates and evaluates Drools rules against one consistent configuration. The decision policy combines the findings. The intended benefit is lower effort to change a supported policy. Performance and detection gains still require measurement.

With healthy dependencies, both V2 configurations must reproduce all seven V1 rules with the same thresholds, units, history and decision policy. Two rules depend on whether a counterparty has already appeared in the window. A historical count alone cannot answer that question.

## [Events, activities and features](../technical-design/v2.md#events-activities-and-features)

**D8 · V2 names confirmed, implementation planned.** An `EventModel` describes a business occurrence. Each `ActivityModel` records one analytical perspective on it. Both legs of a transfer retain the upstream `eventId` and `eventType`. Each has its own `activityId` and a direction expressed by `activityType`. Features measure activity over eligible history. Q6 remains open on the scope of event ID uniqueness.

## [Counterparty compatibility](../technical-design/v2.md#counterparty-compatibility)

**Decisions D1 and D2 · Confirmed behavior, planned implementation.** Configurable `EXISTS` tests whether a known value occurs in eligible history. Preserve nullable counterparty IDs in storage and exclude unknown IDs from distinct counts. Count distinct known recipients and incoming sources separately for the sender over 24 hours. Include the current recipient once. Only a self-transfer can add the sender as an incoming source, and only if absent. A failed lookup cannot establish absence.

## [Concurrent counterparty observations](../technical-design/v2.md#concurrent-counterparty-observations)

**Question Q4 · Deferred.** A distinct count and a membership check can disagree when a write becomes visible between reads. The reviewer proposes a consistent historical view for each related pair, preferably one SQL statement initially. Decision D4 keeps configuration stable. It cannot freeze the history read by a request.

## [When configuration takes effect](../technical-design/v2.md#when-configuration-takes-effect)

**Decision D4 · Confirmed for RQ2, V2 planned.** V2-A loads configurable features and Drools rules at startup. A change requires a restart. V2-B activates a validated configuration while serving requests. An internal revision identifies the immutable configuration used by each evaluation. An in-flight request keeps its original snapshot. A failed update leaves the active revision intact.

## [Event synchronization](../technical-design/v2.md#event-synchronization)

**D9 · V2.0 scope confirmed, unimplemented.** A separate API call writes submitted activity, including blocked attempts, directly to ClickHouse. The producer retries with the same identity and payload. Evaluation accounts for the current event once. The MySQL Inbox is required in a later release. V1 has no such write endpoint.
