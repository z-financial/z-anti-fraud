# Knowledge completeness review for Noa

**Approved and merged at [`165d087`](https://github.com/z-financial/z-anti-fraud/commit/165d087c65ba63dc4cc882b9d3223dce111a579e).** Noa reconstructed the architectural history, decisions and open questions using the shared pages. The review found no blockers. The original motivation for [direct API synchronization](../technical-design/v2.md#event-synchronization) remains uncertain. Approval covers the reviewed revision only. The method below can be reused for later checks.

## Review method

State the revision or review copy you can see. Check that the [register](../decisions/transfer-evaluation.md#deferred-architecture-questions) contains Q1–Q6 and that [generator evidence](../archive/reconciliation.md#identity-evidence) is present. If either is missing, report that the copy predates this handoff.

On the first pass, use the [shared documentation](../README.md) alone. Follow links into archived designs where needed. Leave private conversations, the evidence register, implementation files and personal recollection aside. The [workflow](../../workflow/review.md#knowledge-completeness-review) explains how to report a gap.

## What to reconstruct

1. **Evolution.** From the [historical record](../archive/reconciliation.md), explain why risk recommendations and quotas have different owners, how confirmation-only transfers gave way to submissions, and why direct API sync displaced asynchronous ingestion for the initial V2 scope.
2. **Alternatives.** Explain why the router selects rules, why distinctness belongs to individual counts, and how the earlier three-rule and restart-only drafts relate to the seven-rule baseline and three research configurations.
3. **Decisions and constraints.** Trace [D1–D7](../decisions/transfer-evaluation.md#december-review-decisions) to the problems they solve. Distinguish current V1 behavior, confirmed V2 direction, historical examples, proposals and [measured evidence](../research/evaluation.md#distinguishing-the-two-runs).
4. **Open questions.** Use the cases below to explain what remains undecided. Identify any missing trade-off or assumption. There is no need to choose a design or assign priorities in this review.

| Questions | Test of understanding |
| --- | --- |
| Q1–Q3 | For a [repeat recipient](../technical-design/v2.md#counterparty-compatibility), explain which current value is needed, who could project the result and where configuration might require new Java support. |
| Q4 | Explain how [a write between two reads](../technical-design/v2.md#concurrent-counterparty-observations) can hide a violation under one configuration revision. |
| Q5 | Reconstruct the [overlapping timing example](../research/evaluation.md#change-timing). Which five measurements are fixed and which boundaries remain proposals? |
| Q6 | Trace [two producers issuing the same ID](../domain/transfers.md#identity-across-versions) through retries, activity identity, history exclusion and aggregation. Explain what a generator domain guarantees. |

## Return to Reed and Julian

For each gap, identify the page, the missing fact or rationale, why it affects interpretation and the evidence needed to resolve it. Mark inaccessible evidence explicitly. A well-explained open choice can pass the completeness review. If the reader needs a private conversation to understand a significant decision, the shared page needs revision.

Reed can investigate missing context. Julian and Noa will decide when and in what order to discuss Q1–Q6.
