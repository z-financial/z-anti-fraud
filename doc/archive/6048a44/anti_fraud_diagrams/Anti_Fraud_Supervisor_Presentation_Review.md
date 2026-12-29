# Z-Anti-Fraud · Supervisor presentation

Zhiyuan Sun · MSc research project

## Page 1 · Research question

**How can a dedicated anti-fraud architecture support effective and efficient fraud detection in modern fintech transaction systems?**

**Anti-fraud** · Rules, data analysis and human investigation help identify suspicious activity and reduce fraud losses.

**Fraud and related crime** · Phishing · Account takeover · Money laundering.

![Potential money mule pattern: 21 senders pay Account A within 24 hours. When A tries to transfer money onward, the configured rule recommends BLOCK.](Anti_Fraud_Supervisor_Presentation_assets/money-mule-scenario.svg)

## Page 2 · Research scope and approach

<!-- PDF layout: image-only; omit the section heading and page footer. -->

![Research scope and approach: organisations configure detection components; successive prototypes provide evidence to evaluate and refine the architecture.](Anti_Fraud_Supervisor_Presentation_assets/research-scope-architecture-vs-service-tuning.svg)

## Page 3 · Research sub-questions and evaluation

<!-- PDF layout: image-only; omit the section heading and page footer. -->

![Four research sub-questions and experiments: reducing end-to-end evaluation latency; efficient introduction of chosen rule or model changes; using reviewed case outcomes to help rules and models evolve; and coordination of detectors and data sources, including potential GNNs and graph storage.](Anti_Fraud_Supervisor_Presentation_assets/research-questions-and-evaluation.svg)

<!-- Presenter note: RQ2 asks how easily a chosen rule or model change can be introduced. RQ3 asks: How can the architecture use reviewed case outcomes to help rules and models evolve? Link outcomes to original evaluations and their rule/model versions, then use that evidence to test proposed changes. People may guide changes; automatic learning is not required. -->

## Page 4 · Overall architecture

![Target architecture: real-time recommendations, background data updates, and feedback from reviewed cases.](Anti_Fraud_Supervisor_Presentation_assets/target-architecture-overview.png)

- **Evaluate** · Give an immediate risk recommendation.
- **Process events** · Update risk data in the background.
- **Learn** · Use reviewed cases to improve detection.

## Page 5 · Demo timeline and status

| Version | Focus | Milestones | Status |
| --- | --- | --- | --- |
| **V1** | Synchronous risk baseline | **26 Nov 2026** demo | **MVP built; baseline measured** |
| **V2.0** | Configurable routing, features and rules | **10 Dec 2026** design · **25 Jan 2027** prototype | **In design** |
| **V2.x** | Asynchronous ingestion and ML | **11 Feb 2027** demo | **Planned** |
| **V3** | Feedback and rules + ML experiments | **25 Feb** design · **20 Mar** prototype · **1 Apr 2027** evaluation | **Planned** |

Graph analysis is optional. [Proposal timeline](Anti_Fraud_Research_Proposal.md#61-phases-and-dependencies)

## Page 6 · Where Demo 1 fits

![Demo 1 scope within the target architecture.](../diagrams/demo-1-scope-overview.png)

**Demo 1 establishes synchronous evaluation using historical features and rules.**

## Page 7 · Demo 1 architecture

![Demo 1: the current transfer and ClickHouse history feed rule evaluation and a risk recommendation.](Anti_Fraud_Supervisor_Presentation_assets/demo-1-v1-architecture-components.png)

- **Adapter and Coordinator** · Prepare the event and run the evaluation.
- **Feature Service** · Calculate risk features from account history.
- **Rule Engine** · Check rules and report alerts.
- **Decision Engine** · Recommend `ALLOW` or `BLOCK`; report `UNAVAILABLE` if needed.

The business service makes the final decision.

## Page 8 · Money mule example · Evaluation flow

<!-- PDF layout: image-only; omit the section heading and page footer. -->

![Money mule example: the Feature Service counts 21 incoming senders, the Rule Engine matches the configured limit, and the Decision Engine returns a BLOCK recommendation.](Anti_Fraud_Supervisor_Presentation_assets/money-mule-detection-flow.svg)

## Page 9 · Demo 1 test results

<!-- PDF layout: image-only; omit the section heading and page footer. -->

![Saved test results: 10,000 completed evaluations, ALLOW and BLOCK totals, and three actual CSV requests with numbered comments explaining the matched rules and recommendations.](Anti_Fraud_Supervisor_Presentation_assets/demo-1-test-results.svg)

## Acknowledgements

<!-- PDF position: after Page 9 and before Appendix A. -->

**Thank you for taking the time to review my work and share your feedback.**

**Thank you to my supervisor, Dr Michael Russell.**

**Special thanks to my friend Seina Arakaki for reviewing my presentation.**

## Page 10 · Appendix A · Demo 1 rules and checks

**Exceeding a limit triggers an alert and `BLOCK`. Equality is allowed.**

| Rule | Limit |
| --- | ---: |
| Outgoing amount · 24h | €5,000 |
| Outgoing operations · 24h | 50 |
| Single-transfer amount | €1,000 |
| Outgoing amount · 7 days | €20,000 |
| Outgoing operations · 7 days | 200 |
| Distinct outgoing targets · 24h | 20 |
| Distinct incoming sources · 24h | 20 |

**200 synthetic cases** · Boundaries, combined alerts, retries, counterparties and window expiry.

**Expected:** 132 `ALLOW` · 68 `BLOCK`.

**Window example** · Same €800 transfer: **€5,100 → `BLOCK`**, then **€4,900 → `ALLOW`** one minute later as older history expires. [Test guide](../../../../scripts/DEMO_1_TEST_GUIDE.md)

## Page 11 · Appendix B · Demo 1 baseline measurements

**1 million history rows · 500,000 transfers · 10,000 accounts · 8 days**

| Sender group | Active senders | Historical transfers | Share |
| --- | ---: | ---: | ---: |
| Busy | 1,000 | 350,056 | 70.01% |
| Regular | 3,000 | 124,839 | 24.97% |
| Sparse | 5,899 | 25,105 | 5.02% |

**Setup** · Local Docker · Fixed history · 500 warm-up + 10,000 measured requests · Concurrency 1.

**Throughput:** 47.54 requests/s.

**Client latency:** p50 **20.24 ms** · p95 **24.14 ms** · p99 **31.72 ms**.

**Results:** 10,000 HTTP 200 · 7,211 `ALLOW` · 2,789 `BLOCK` · Zero failed requests or timeouts.

[CSV (local)](../../../research/README.md#local-evidence) · [Summary (local)](../../../research/README.md#local-evidence) · [Test instructions](../../../../scripts/PERFORMANCE_TEST_GUIDE.md)

## Page 12 · Appendix C · Grafana dashboard

![Grafana dashboard showing throughput, server latency percentiles and API outcomes.](Anti_Fraud_Supervisor_Presentation_assets/grafana-performance-2026-11-26.jpg)

**Grafana:** rolling server metrics. **Previous page:** client measurements.

Local sequential baseline; higher concurrency remains to be tested.

[Open dashboard time range](http://localhost:3000/d/risk-api-performance/risk-api-performance?from=2026-11-26T16:48:25.375Z&to=2026-11-26T16:53:35.628Z&timezone=browser&refresh=5s)

## Page 13 · Appendix D · Rule code example

**€4,800 history + €400 current transfer = €5,200 → `BLOCK`**

The rule compares history with the allowance remaining after the current transfer:

```java
return outcome(ruleId, history > limit - increment, violationCode);
```

**480,000 > 500,000 − 40,000** · Amounts in cents; subtraction avoids overflow.

[Feature query](../../../../src/main/java/com/example/zantifraud/feature/persistence/clickhouse/AccountAssetMovementRepository.java) · [Rule Engine](../../../../src/main/java/com/example/zantifraud/evaluation/rule/RuleEngine.java)

## Page 14 · Appendix E · V2.0 design

![Planned V2.0 architecture: configurable evaluation and a separate event sync API.](Anti_Fraud_Supervisor_Presentation_assets/demo-2-v2.0-architecture.png)

- **Evaluate** · Select rules, retrieve features, assess risk.
- **Sync** · Write activity history to ClickHouse.
- **Update** · Validate and activate configuration while running.

## Page 15 · Appendix F · A configurable policy

**Eight transfers in ten minutes. A ninth arrives → flag the burst.**

![Routing, feature and rule configuration for the proposed ten-minute burst policy.](Anti_Fraud_Supervisor_Presentation_assets/demo-2-v2.0-config-examples.png)

## Page 16 · Appendix G · V1 versus V2.0

| | V1 | Planned V2.0 |
| --- | --- | --- |
| **Features** | Queries defined in Java | Configurable measurements |
| **Rules** | Conditions defined in Java | Drools rules and parameters |
| **Add the burst policy** | Change code, build, deploy | Update definitions, validate, activate |

**Evaluate:** same-policy agreement · latency · throughput · policy activation time.

<!-- Presenter note: V2.0 here follows the source presentation's live-update direction.
The consolidated technical draft still specifies restart-based loading; align it before implementation.
See Anti_Fraud_Supervisor_Presentation_V2_0.md for design references.
-->

## Page 17 · Appendix H · References

1. Diao, Y. and Geracioti, I. (2017). [Mastermind: Using Uber Engineering to Combat Fraud in Real Time](https://www.uber.com/us/en/blog/mastermind/). Uber Engineering.

2. Li, M., Allan, G. and Kansal, V. (2019). [Griffin, an Anti-fraud Risk Rule Engine Making Billions of Predictions Daily](https://engineering.grab.com/griffin). Grab Engineering.

3. IBM. [AML-Data / AMLworld](https://github.com/IBM/AML-Data). Synthetic financial transaction dataset.

4. IEEE-CIS / Vesta (2019). [IEEE-CIS Fraud Detection](https://www.kaggle.com/competitions/ieee-fraud-detection/data). Kaggle dataset.

5. [Reproducible Machine Learning for Credit Card Fraud Detection - Practical Handbook](https://fraud-detection-handbook.github.io/fraud-detection-handbook/Foreword.html). Foreword.

6. Fathony, R., Ng, J. and Chen, J. (2023). [Interaction-Focused Anomaly Detection on Bipartite Node-and-Edge-Attributed Graphs](https://engineering.grab.com/files/Interaction-Focused%20Anomaly%20Detection%20on%20Bipartite%20Node-and-Edge-Attributed%20Graphs.pdf). IJCNN, pp. 1-10.
