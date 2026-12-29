# Migration queue

[Current work](../../CURRENT.md) · [Inventory](../archive/inventory.tsv) · [Migration procedure](../../workflow/migration.md)

| Stage | State | Exit condition |
| --- | --- | --- |
| Preserve the original documents | Complete for the 80 files under `doc/` | Original path, blob, reading copy and digest recorded. Missing dependencies disclosed. |
| Establish the first documentation path | Ready for review | The design reviewer can explain the V1 outage policy from the product and design pages. The engineer can locate the relevant tests. |
| Review V2 | Open | The project owner resolves the activation and rule-parity questions, or explicitly defers them. |
| Reconcile remaining designs | Pending | Map event identity, deduplication, historical consistency and integration choices to current topics. Identify any superseded scope. |
| Review research evidence | Pending | Confirm dataset usage rights, exact run provenance and the minimum experiments for each research question. |
| Review historical discussions | Pending | Group relevant Software Project and local discussions by issue. Preserve evidence privately and promote confirmed outcomes to current pages. |

Continue from the first unresolved question. Historical chat import, publication and changes to runtime behavior are separate work.
