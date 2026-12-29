# Z-Anti-Fraud · Current work

[Directory map](doc/README.md) · [Quick recall](doc/abstracts/topics.md) · [Participants](doc/planning/roles.md) · [Release review](doc/planning/release.md) · [Workflow](workflow/README.md)

## Where we are

| Topic | What is established | Next question |
| --- | --- | --- |
| [V1 evaluation](doc/technical-design/v1.md) | The inspected code at `6048a44` uses seven transfer rules and preloaded history. | Clarify the abbreviated 503 example in the API contract. |
| [Demo 1](doc/research/evaluation.md) | A saved run measured 10,000 single-client requests. | Can the original build and configuration be recovered for a fair comparison? |
| [V2 proposal](doc/technical-design/v2.md) | Two documents disagree on when configuration takes effect. | Julian to decide the activation scope and which rules to migrate. |
| [Migration](doc/archive/README.md) | The initial 80-file collection is archived. The V1 transfer path is the first worked example. | Review the remaining archive and discussions by topic. |

The new pages describe the local source baseline. No new product decision, runtime verification, chat import or remote synchronization is implied. The MSc research uses an independent prototype. Live Z-Financial integration remains a separate objective.

## Next review

Noa can start with the [open decisions](doc/decisions/transfer-evaluation.md#open-choices). Reed can check behavior against the referenced version. Record agreed changes in the owning documents, then refresh summaries. See the [migration queue](doc/planning/migration.md).
