# Demo 1 and the evaluation plan

## What Demo 1 established

<!-- SUMMARY:START -->
**Reported measurement · 26 November 2026.** A local Docker run evaluated 10,000 sequential requests after 500 warm-ups against one million fixed history rows. Throughput was 47.54 requests per second and client p95 was 24.144 ms. All measured requests returned HTTP 200. The exercise measured a single-client V1 workload. It gives no estimate of fraud accuracy, concurrent capacity or V2 improvement. The exact build used for the run remains unverified.
<!-- SUMMARY:END -->

The research concerns an architecture that teams can adapt to their own policies and models. A rule firing or matching a synthetic expectation cannot establish fraud accuracy. Context and non-invasive integration inform the design. They are outside the four independently measured questions.

The [research proposal](../archive/6048a44/anti_fraud_diagrams/Anti_Fraud_Research_Proposal.md) defines an independent prototype. Live integration with Z-Exchange is outside its stated scope. The [supervisor review](../archive/6048a44/anti_fraud_diagrams/Anti_Fraud_Supervisor_Presentation_Review.md) reports measurements. Earlier [progress notes](../archive/6048a44/anti_fraud_diagrams/Anti_Fraud_Research_Progress.md) describe an earlier rule set.

| Research question | Proposed comparison | Evidence needed |
| --- | --- | --- |
| RQ1 · Latency | Same workload, alternate feature retrieval | Client percentiles, throughput and errors at stated concurrency |
| RQ2 · Adaptability | [Compare V1, V2-A and V2-B](#measuring-policy-changes) | Time until effective, interruptions and failed activation behavior |
| RQ3 · Feedback | Compare decisions before and after reviewed outcomes | Label availability, temporal split and version linkage |
| RQ4 · Multiple strategies | Rules alone versus rules plus a model | Same labeled population, precision, recall and false positives |

## Local evidence

The original run directory `target/performance-v1/` contained `seed-manifest.json`, `summary.json` and `results.csv` at migration time. They are ignored build outputs, outside the document archive. Preserve them in controlled storage before a clean or rerun. The saved summary records 7,211 ALLOW and 2,789 BLOCK, with no failed requests. The checkout used to inspect the material does not identify the original build.

### Distinguishing the two runs

Two reports from 26 November refer to different UTC intervals. Both describe 500 warm-ups followed by 10,000 sequential requests with one million history rows.

| UTC interval | Requests/s | Client p95 | Evidence |
| --- | ---: | ---: | --- |
| 16:03:32–16:08:25 | 34.14 | 39.16 ms | Earlier run report only. No matching raw results recovered. |
| 16:48:58–16:52:28 | 47.54 | 24.144 ms | Saved summary, CSV and supervisor report. Use this row for the reported Demo 1 result. |

All 10,000 saved rows share one run ID and report `rules-v3`, `policy-v1` and HTTP 200. The CSV confirms the decision totals and p95. Matching decision totals across reports do not establish identical builds or environments. Keep these observations separate. Do not infer a speedup or use either as a controlled V2 comparison.

[Demo cases](../../scripts/DEMO_1_TEST_GUIDE.md) · [Data generator](../../scripts/generate_v1_test_data.py) · [Generator tests](../../scripts/test_generate_v1_test_data.py) · [API check](../../scripts/test_v1_docker_api.py) · [Performance procedure](../../scripts/PERFORMANCE_TEST_GUIDE.md) · [Dataset provenance](../archive/6048a44/Z_Anti_Fraud_Dataset_Descriptions_10/samples/PROVENANCE.md)

## Measuring policy changes

<!-- SUMMARY:START -->
**RQ2 · D3–D6 confirmed, experiments pending.** Start with equivalent healthy behavior on all seven rules. Then add an eighth rule that blocks the ninth outgoing transfer by the same sender within ten minutes. Compare V1 with V2-A to assess configurable policy changes and V2-A with V2-B to assess live activation. Record editing, validation, build, activation and total time independently. Verify the changed outcome and the configuration used by each evaluation.
<!-- SUMMARY:END -->

### Healthy baseline

Replay identical requests against fixed history in [all three configurations](../decisions/transfer-evaluation.md#rq2-comparison-baseline). Hold thresholds, event times, units, ordering, concurrency and warm-up constant. Compare status, recommendation, matched rule IDs and reasons per request. Include threshold equality, repeated recipients, self-transfers, null counterparties and current-event exclusion. Investigate every healthy mismatch before attributing any difference to activation. Record the build and effective configuration for each run.

### Controlled change

The [burst policy](../product/transfer-risk.md#research-only-burst-policy) adds a window, feature and rule. Use the same change in every arm. A threshold-only edit would miss this work.

| Arm | Work to observe |
| --- | --- |
| V1 | Change the query and Java rule, test, build and redeploy. |
| V2-A | Change the feature, rule and routing definitions, validate and restart. |
| V2-B | Apply the same definitions as V2-A, validate and activate during traffic. |

Use an input for which the old policy clears the ninth transfer and the new policy blocks it. Check the eighth remains clear and identify the new reason on the ninth. Use equivalent preloaded histories so V1's lack of persistence cannot bias the comparison.

### Change timing

The five measures are agreed. These proposed recording boundaries keep the procedure reproducible without fixing an instrumentation API.

| Measure | Start and end |
| --- | --- |
| Editing | First edit to candidate ready for validation |
| Validation | Start of validation and tests to acceptance or rejection |
| Build | Start of application build to deployable artifact ready. Record a skipped build explicitly. |
| Activation | Candidate accepted to policy active, including deployment or restart. Record any overlap with the build. |
| End-to-end | First edit to first verified changed decision. Record directly, since stages may overlap or repeat. |

Record retries, failures, interrupted requests and the delay from activation to the verifying probe. For a rejected candidate, verify the old revision still serves traffic where applicable. Record failed trials separately. Check [snapshot consistency](../technical-design/v2.md#snapshot-verification) during the switch. Repeat trials and report variation, including operator familiarity. No timings have been measured for this change.

## Resilience

<!-- SUMMARY:START -->
**D7 · Separate experiment, unrun.** A failed V1 history query removes all six history features. Independent V2 groups could retain enough evidence to block. Test partial loss separately from healthy equivalence. Record which observations survived and how they affected the decision.
<!-- SUMMARY:END -->

Use a transfer within the single-amount limit with a seven-day violation and otherwise clear findings. Compare healthy reads, loss of a 24-hour group and loss of all history. In V1 the single query cannot fail by group. Its full failure produces `UNAVAILABLE` for this input. If V2 retains the seven-day match, it can return `BLOCK`. The experiment must test this hypothesis.

Repeat with no surviving match and with an independent single-transfer violation. Record failed groups, missing features, affected rules, reasons, status and recommendation. Keep these trials out of D6 agreement rates and RQ2 timing summaries.
