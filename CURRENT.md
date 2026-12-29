# Z-Anti-Fraud · Current work

[Directory map](doc/README.md) · [Quick recall](doc/abstracts/topics.md) · [Participants](doc/planning/roles.md) · [Release review](doc/planning/release.md) · [Workflow](workflow/README.md)

## Where we are

| Topic | What is established | Next question |
| --- | --- | --- |
| [V1 evaluation](doc/technical-design/v1.md) | Seven rules use preloaded history and the current transfer. The [503 example](doc/risk-api-v1.md#decision-policy) lists all six history failures. | Verify null counterparty rows against ClickHouse. |
| [Demo 1](doc/research/evaluation.md) | A saved run measured 10,000 single-client requests. | Can the original build and configuration be recovered for a fair comparison? |
| [RQ2 comparison](doc/decisions/transfer-evaluation.md#rq2-comparison-baseline) | Compare V1, V2-A at startup and V2-B with live activation using all seven rules. Both V2 configurations are planned. | Define [counterparty counting](doc/technical-design/v2.md#counterparty-compatibility) and select the [policy change](doc/research/evaluation.md#measuring-policy-changes). |
| [Migration](doc/archive/README.md) | The initial 80-file collection is archived. The V1 transfer path is the first worked example. | Review the remaining archive and discussions by topic. |

The first documentation review covered `ffe09a8`. It confirmed the V1 outage explanation and clarified the research plan. The MSc prototype remains independent of live Z-Financial integration.

## Next review

Noa can review the [remaining choices](doc/decisions/transfer-evaluation.md#open-choices). Reed can compare the candidate design with [V1 fixtures](doc/implementation-index/v1.md). See the [migration queue](doc/planning/migration.md) for the remaining historical work.
