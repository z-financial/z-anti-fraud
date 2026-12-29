# Demo 1 and the evaluation plan

## What Demo 1 established

<!-- SUMMARY:START -->
**Reported measurement · 26 November 2026.** A local Docker run evaluated 10,000 sequential requests after 500 warm-ups against one million fixed history rows. Throughput was 47.54 requests per second and client p95 was 24.144 ms. All measured requests returned HTTP 200. The exercise measured a single-client V1 workload. It gives no estimate of fraud accuracy, concurrent capacity or V2 improvement. The exact build used for the run remains unverified.
<!-- SUMMARY:END -->

The [research proposal](../archive/6048a44/anti_fraud_diagrams/Anti_Fraud_Research_Proposal.md) defines an independent prototype. Live integration with Z-Exchange is outside its stated scope. The [supervisor review](../archive/6048a44/anti_fraud_diagrams/Anti_Fraud_Supervisor_Presentation_Review.md) reports measurements. Earlier [progress notes](../archive/6048a44/anti_fraud_diagrams/Anti_Fraud_Research_Progress.md) describe an earlier rule set.

| Research question | Proposed comparison | Evidence needed |
| --- | --- | --- |
| RQ1 · Latency | Same workload, alternate feature retrieval | Client percentiles, throughput and errors at stated concurrency |
| RQ2 · Adaptability | [Compare V1, V2-A and V2-B](#measuring-policy-changes) | Time until effective, interruptions and failed activation behavior |
| RQ3 · Feedback | Compare decisions before and after reviewed outcomes | Label availability, temporal split and version linkage |
| RQ4 · Multiple strategies | Rules alone versus rules plus a model | Same labeled population, precision, recall and false positives |

## Local evidence

The original run directory `target/performance-v1/` contained `seed-manifest.json`, `summary.json` and `results.csv` at migration time. They are ignored build outputs, outside the document archive. Preserve them in controlled storage before a clean or rerun. The saved summary records 7,211 ALLOW and 2,789 BLOCK, with no failed requests. The checkout used to inspect the material does not identify the original build.

[Demo cases](../../scripts/DEMO_1_TEST_GUIDE.md) · [Data generator](../../scripts/generate_v1_test_data.py) · [Generator tests](../../scripts/test_generate_v1_test_data.py) · [API check](../../scripts/test_v1_docker_api.py) · [Performance procedure](../../scripts/PERFORMANCE_TEST_GUIDE.md) · [Dataset provenance](../archive/6048a44/Z_Anti_Fraud_Dataset_Descriptions_10/samples/PROVENANCE.md)

## Measuring policy changes

The [three configurations](../decisions/transfer-evaluation.md#rq2-comparison-baseline) are confirmed. The following procedure is proposed. V2 results are pending.

1. Replay identical history and requests against all three configurations. Compare recommendations, unavailable outcomes and matched rule IDs for all seven baseline rules, including the [counterparty cases](../technical-design/v2.md#counterparty-compatibility).
2. Add the same new policy in each configuration. The [presentation](../archive/6048a44/anti_fraud_diagrams/Anti_Fraud_Supervisor_Presentation_V2_0.md) suggests flagging the ninth transfer in ten minutes. Verify that eight clear this rule and the ninth triggers it. A threshold-only edit would miss the feature-definition work because V1 already loads thresholds at startup.
3. For V1 versus V2-A, record editing, validation, build and deployment time separately. For V2-A versus V2-B, measure time from a validated change to the first request using it, interrupted requests and behavior on invalid updates. Keep the workload and concurrency fixed. Check that each response reflects a single policy version.
