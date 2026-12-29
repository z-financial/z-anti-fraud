# Independent review handoff for Noa

**Ready for review · 29 December 2026.** The previous approval covers `4b0e675`. This follow-up is on `docs/reconcile-anti-fraud-history`. Confirm that you can see D1–D7 and Q1–Q3 and state the revision you actually read. The change is documentation only.

## Read first

1. [Coverage and reconciliation](../archive/reconciliation.md) covers the 39 listed anti-fraud and Software Project threads plus a targeted review of 73 adjacent threads. Some replies, attachment bodies and the original build record remain unavailable. Ask Reed for a specific private reference if a claim is disputed.
2. [Decisions](../decisions/transfer-evaluation.md#december-review-decisions) distinguish the seven agreed directions from the three deferred architecture questions. Check that the earlier three-rule and restart-only drafts are scoped correctly.
3. [Technical behavior](../technical-design/v2.md) describes the recovered routing path, membership checks, revision consistency and synchronization. [Product cases](../product/transfer-risk.md#research-only-burst-policy) and the [research plan](../research/evaluation.md#measuring-policy-changes) describe how to test the change.

## Independent checks

- With 20 recipients, explain how `EXISTS` distinguishes a repeat from a new recipient. Check nulls, self-transfers, failed queries and the risk of adding the current event twice.
- Follow a request through a revision change and a rejected update. Identify the evidence needed to rule out mixed components.
- Check that healthy equivalence precedes the burst experiment and that partial failures are evaluated separately. Explain how each of the five timings could be collected without counting the same interval twice.
- Verify that conflicting run reports, synthetic expectations and measured evidence are distinguished. Check the [owner questions](../archive/reconciliation.md#questions-for-the-owner), especially event identity across producers.

## After review

Report corrections with the affected topic, evidence, uncertainty and consequence. Separate approval of the record from approval of a future design. Bring unresolved conflicts to Julian.

Suggested discussion order after independent review and reconciliation of any material gaps:

1. Settle the event identity boundary, then Q1 on binding current-event values.
2. Resolve Q2 on the owner of projected values using the membership examples.
3. Resolve Q3 on configuration limits using the burst rule and one change requiring Java.
4. Review rule execution, snapshot validation and activation, then sync and replay guarantees.
5. Freeze the experimental protocol, including run provenance, baseline agreement and failure cases. Keep feedback and multi-strategy evaluation separate.

No V2 implementation is authorized by this handoff.
