# Z-Anti-Fraud · Supervisor presentation

Zhiyuan Sun · MSc research project

## Page 1 · Research question and subquestions

**How can a dedicated anti-fraud architecture support effective and efficient fraud detection in modern fintech transaction systems?**

- **RQ1 — Real-Time Detection:** How can an anti-fraud system provide effective fraud detection while maintaining low latency for synchronous transaction processing?
- **RQ2 — Adaptability:** How can the system rapidly adapt to changing fraud patterns and detection requirements without tightly coupling fraud logic to core business services?
- **RQ3 — Continuous Evolution:** How can asynchronous analysis and feedback mechanisms enable the anti-fraud system to continuously improve its detection capabilities?
- **RQ4 — Multi-Strategy Detection:** How can rules, machine-learning models, and graph-based analysis be coordinated to detect different types of fraudulent behaviour?

## Page 2 · Overall architecture

![Target architecture. Synchronous evaluation returns a risk recommendation. Asynchronous processing updates risk data. Feedback from reviewed cases helps improve rules and models.](Anti_Fraud_Supervisor_Presentation_assets/target-architecture-overview.png)

- **Synchronous risk decision** uses the current event and recent activity to give the business service an immediate recommendation.
- **Asynchronous data processing** updates features and relationships in the background.
- **Feedback and learning** uses reviewed cases to improve rules and models for future decisions.

## Page 3 · Demo outcomes, timeline and status

| Demo / version | Expected outcome | Target milestones | Status |
| --- | --- | --- | --- |
| **Demo 1 · V1** | Establish a synchronous transfer-risk baseline using ClickHouse and Java rules. | **26 Nov 2026** Demo 1 and baseline findings. | **MVP built.** Synthetic functional checks passed. Baseline measurements are pending. |
| **Demo 2 · V2.0** | Make detection easier to change through configurable routing, features and rules. | **10 Dec 2026** V2 design. **25 Jan 2027** working prototype. | **In design.** |
| **Demo 2 · V2.x** | Extend the prototype with asynchronous ingestion and a simple ML model. | **11 Feb 2027** Demo 2 and comparative findings. | **Planned.** |
| **Demo 3 · V3** | Test a feedback cycle and compare rules alone with rules plus ML. Graph analysis is optional. | **25 Feb 2027** design. **20 Mar** minimum prototype. **1 Apr** final evaluation. | **Planned.** |

The proposal sets milestones for Demo 2 as a whole. V2.x is the planned follow-on to V2.0. [Proposal timeline](Anti_Fraud_Research_Proposal.md#61-phases-and-dependencies)

## Page 4 · Demo 1 architecture

![V1 evaluation flow. The current transfer and two features from one ClickHouse query feed the Java rules. The Decision Engine returns a risk recommendation. Test fixtures seed the transfer history.](Anti_Fraud_Supervisor_Presentation_assets/demo-1-v1-architecture.png)

The service makes one synchronous ClickHouse query for the sender’s 24-hour outgoing transfer history. The Java rules use those features and the current transfer. The upstream service decides whether to execute the transfer.

## Page 5 · Demo 1 data and results

## Page 6 · Demo 1 code example

**Example** · An account sent €4,800 over the past 24 hours. The current €400 transfer brings the projected total to €5,200, above the €5,000 limit.

**Feature query excerpt** · The full query fixes the account scope, outgoing event type and time bounds, and excludes the current event.

```sql
SELECT uniqExact(operation_id) AS transfer_out_count,
       coalesce(sum(toInt128(amount)), toInt128(0)) AS transfer_out_amount
FROM account_asset_movements FINAL
```

**Java rule excerpt** · Compare the history with the allowance left after the current transfer. This avoids adding amounts that could overflow.

```java
long remainingAllowance = transferOutAmount24hLimit - transfer.amount();
if (history > remainingAllowance) {
    return new RuleOutcome(TRANSFER_OUT_LIMIT_RULE, RuleOutcomeStatus.MATCHED,
            "TRANSFER_OUT_AMOUNT_24H_LIMIT_EXCEEDED");
}
```

[V1 feature query](../../src/main/java/com/example/zantifraud/feature/persistence/clickhouse/AccountAssetMovementRepository.java) · [V1 Rule Engine](../../src/main/java/com/example/zantifraud/evaluation/rule/RuleEngine.java)

## Page 7 · Additional information · V2.0 design

![Planned V2.0 design. Active config drives routing, feature queries and the Drools rules. A separate sync API writes activity history to ClickHouse.](Anti_Fraud_Supervisor_Presentation_assets/demo-2-v2.0-architecture.png)

- **Evaluate** · The Router selects rules by event type. The Feature Service queries the required history. Drools evaluates the current event and the features.
- **Sync events** · A separate API writes activity history directly to ClickHouse.
- **Apply config** · The plan is to check for changes periodically, validate them, save them in MySQL and activate them for new requests. Each evaluation uses one config snapshot.

## Page 8 · Additional information · How config drives an evaluation

Eight outgoing transfers were submitted in ten minutes. A ninth arrives. The proposed policy flags the burst when the projected count reaches nine.

![Simplified ten-minute burst policy. Routing config selects the transfer-burst rule for transfers. Feature config counts distinct outgoing transactions. Rule config supplies a limit of nine, and Drools checks the history count plus the current transfer.](Anti_Fraud_Supervisor_Presentation_assets/demo-2-v2.0-config-examples.png)

## Page 9 · Additional information · Compare V1 and V2.0

| | Demo 1 · V1 | Demo 2 · V2.0 design |
| --- | --- | --- |
| **Add the ten-minute burst policy** | Add a ClickHouse query and Java rule, merge the change, release and deploy. | Update the route and feature config and add the Drools rule. The running service loads the validated update. |
| **Evaluate a transfer** | Query ClickHouse synchronously and apply the rules defined in Java. | Query ClickHouse synchronously for the selected features and apply the selected Drools rules. |

**What we will measure** · Compare decision agreement, latency and throughput with the same rules and inputs. Then measure how long the burst policy takes to activate in each version and whether it interrupts evaluations.
