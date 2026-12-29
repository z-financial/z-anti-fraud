# Migration queue

[Current work](../../CURRENT.md) · [Inventory](../archive/inventory.tsv) · [Migration procedure](../../workflow/migration.md)

| Stage | State | Exit condition |
| --- | --- | --- |
| Preserve the original documents | Complete for the 80 files under `doc/` | Original path, blob, reading copy and digest recorded. Missing dependencies disclosed. |
| Establish the first documentation path | Reviewed at `ffe09a8` | The reviewer explained the V1 outage cases from the documents and checked the implementation references. |
| Review V2 | [Comparison agreed](../decisions/transfer-evaluation.md#rq2-comparison-baseline) | Resolve [nullable distinct counts and membership](../technical-design/v2.md#counterparty-compatibility) before implementing the two counterparty rules. |
| Reconcile remaining designs | Pending | Map event identity, deduplication, historical consistency and integration choices to current topics. Identify any superseded scope. |
| Review research evidence | Pending | Confirm dataset usage rights, exact run provenance and the minimum experiments for each research question. |
| Review historical discussions | Pending | Group relevant Software Project and local discussions by issue. Preserve evidence privately and promote confirmed outcomes to current pages. |

Continue from the first unresolved question. Historical chat import, publication and changes to runtime behavior are separate work.
