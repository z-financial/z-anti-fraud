# Z-Anti-Fraud · V2.0 architecture and improvements over V1

Zhiyuan Sun · MSc research project

## Page 1 · Why V2.0?

**Make detection easier to change.**

**V1:** implemented baseline · **V2.0:** proposed design.

- **V1** · Historical queries and rule logic are defined in Java.
- **V2.0** · Configure which rules run, what they measure and when they alert.
- **Goal** · Activate supported policy changes while the service runs.

## Page 2 · V2.0 architecture

![Planned V2.0 architecture: configurable evaluation, event sync and live configuration updates.](Anti_Fraud_Supervisor_Presentation_assets/demo-2-v2.0-architecture.png)

- **Evaluate** · Return a risk recommendation.
- **Sync** · Store submitted activity in ClickHouse.
- **Update** · Validate configuration, save it in MySQL, then activate it.

## Page 3 · Component responsibilities

| Component | Role |
| --- | --- |
| **Coordinator** | Run the evaluation using one configuration snapshot. |
| **Router** | Select rules by event type. |
| **Feature Service** | Calculate the historical features those rules need. |
| **Drools Rule Engine** | Evaluate the current event and features. |
| **Decision Engine** | Return a recommendation or `UNAVAILABLE`. |

The business service makes the final decision.

## Page 4 · Three configuration choices

| Configuration | Controls | Example |
| --- | --- | --- |
| **Routing** | Which rules run | Transfers → burst rule |
| **Features** | What history measures | Outgoing transfer count over ten minutes |
| **Rules and parameters** | When to alert | Flag the ninth transfer |

A **feature** is a measurement used by a rule.

Configuration uses supported sources and operations; new platform capabilities may require code changes.

## Page 5 · Example: add a burst policy

**Eight transfers in ten minutes. A ninth arrives → flag the burst.**

![Example routing, feature and rule configuration for the proposed burst policy.](Anti_Fraud_Supervisor_Presentation_assets/demo-2-v2.0-config-examples.png)

- **V1** · Change query and rule code → test → build → deploy.
- **V2.0** · Add feature, rule and route → validate → activate.

Add the burst rule alongside the existing transfer rules.

## Page 6 · Live configuration updates

```mermaid
flowchart LR
    A[Edit definitions] --> B[Periodic change check]
    B --> C[Validate together]
    C --> D[Commit to MySQL]
    D --> E[Activate for new requests]
```

- Validate routes, feature dependencies, parameters and rule compilation together.
- Requests already running keep their original configuration snapshot.
- Invalid changes leave the active configuration in place.

**Goal:** update supported policies without rebuilding or restarting the application.

## Page 7 · Event sync and risk evaluation

```mermaid
flowchart LR
    U[Business service] --> S[Event Sync API]
    S --> H[(ClickHouse history)]
    U --> E[Risk Evaluation API]
    H --> E
    E --> R[Risk recommendation]
```

- **Sync** · Write submitted activity and confirm success.
- **Evaluate** · Read history and assess the current event.
- **Retries** · Identical events count once in history.

V2.0 uses direct API writes. Asynchronous ingestion follows in V2.x.

## Page 8 · Improvements over V1

| Area | V1 | Planned V2.0 |
| --- | --- | --- |
| **Rule selection** | Application code | Routing configuration |
| **Historical features** | Java queries | Configurable measurements |
| **Rule logic** | Java conditions | Drools rule files |
| **Threshold changes** | Loaded at startup | Validated live updates |
| **History ingestion** | Seed scripts | Event Sync API |

**Main benefit:** easier policy changes. Performance and detection gains require evaluation.

## Page 9 · How we will evaluate V2.0

| Experiment | Measure |
| --- | --- |
| Same policies and inputs | Recommendation and alert agreement |
| Same baseline workload | Throughput, p50/p95/p99, API outcomes |
| Add the burst policy | Time to activation; interrupted requests |
| Update during requests | Consistent configuration; rejection of invalid updates |
| Retry event sync | Correct history without duplicate counting |

**Starting workload:** 1 million history rows and 10,000 requests.

ML and feedback experiments follow in later stages; graph analysis is optional.

<!-- Presenter notes and references (not slide content):
- Based on [Original presentation](Anti_Fraud_Supervisor_Presentation.md).
- Technical detail: [Router](../design/Z_Anti_Fraud_Risk_Router_Design_V2.md), [Feature Service](../design/Z_Anti_Fraud_Feature_Service_Design_V2.md), [Rule Engine](../design/Z_Anti_Fraud_Rule_Engine_Design_V2.md).
- The [consolidated draft](../design/Z_Anti_Fraud_End_to_End_Design_V2.md) specifies restart-based loading. This deck follows the original presentation's live-update direction; align the lifecycle before implementation.
- Migrate the current V1 policy, including the recently added rules; older examples cover a subset.
- Sync submitted events, including blocked attempts. Preserve event identity and payload on retry. Wait for a prior event's sync acknowledgement when evaluation depends on it.
- Compare equivalent history, requests, concurrency and warm-up. The baseline uses fixed seeded history; API evaluations do not currently persist requests. Detection quality needs labelled data.
- Configuration uses an in-memory snapshot during evaluation. MySQL stores configuration; ClickHouse stores activity.
- [Test instructions](../../../../scripts/PERFORMANCE_TEST_GUIDE.md).
-->
