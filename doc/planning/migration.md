# Migration queue

[Current work](../../CURRENT.md) · [Inventory](../archive/inventory.tsv) · [Migration procedure](../../workflow/migration.md)

| Stage | State | Evidence or exit condition |
| --- | --- | --- |
| Preserve the original documents | Complete | [80 files](../archive/recovery.md) with recovery instructions and known gaps. |
| Establish the knowledge base | Approved at `4b0e675` | V1 product and technical pages, example responses, implementation index and workflow reviewed. |
| Reconcile initial history | Approved for merge at `fdd96cd` | [Original coverage](../archive/reconciliation.md#coverage-and-limits) included 112 threads. Approval covered the shared record. |
| Recover identity context | Accessible scope reviewed | 13 additional threads plus focused rechecks. [Identity evidence](../archive/reconciliation.md#identity-evidence) distinguishes generator behavior, Exchange evolution and the open anti-fraud contract. |
| Knowledge completeness | Approved and merged at [`165d087`](https://github.com/z-financial/z-anti-fraud/commit/165d087c65ba63dc4cc882b9d3223dce111a579e) | [Independent review](review-handoff.md) found one non-blocking gap in the original API synchronization rationale. |
| Resume architecture | Ready for prioritization | Julian and Noa will choose the order of [Questions Q1–Q6](../decisions/transfer-evaluation.md#deferred-architecture-questions). All six remain open. |
| Research follow-up | Pending | Identify build and workload provenance, verify null fixtures, review data permissions and settle the measurement protocol. |

Keep inaccessible sources marked as gaps. Reopen specific topics if new evidence changes the record. Review approval does not establish implementation or authorize publication.
