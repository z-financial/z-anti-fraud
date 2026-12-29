# Noa’s design review guide

Start with [current work](CURRENT.md) and [participants and responsibilities](doc/planning/roles.md). For quick recall, scan the [topic abstracts](doc/abstracts/topics.md). Follow a topic into its product rules, technical design, [decisions](doc/decisions/transfer-evaluation.md) or research evidence. The [directory map](doc/README.md) lists the available entry points.

## Reviewing a question

1. Identify the version, user or calling service, expected outcome and decision owner. Check the latest document revision you can actually read.
2. Walk the normal path, one boundary and one failure. Look for an implicit assumption about money, time, identity, data freshness or ownership. Ask whether the design answers the question without opening Java.
3. For a gap in intent, compare the effective decision with the relevant proposal. Search accessible prior discussions only as needed. Cite the source, speaker and scope privately. Mark missing or summary-only evidence. Never reconstruct a quote.
4. Send implementation questions to Reed with the exact behavior to verify. Bring competing product choices, evidence and consequences to Julian. Keep unresolved choices open.

## Handoff

Use the [handoff template](workflow/templates/handoff.md). Identify the affected topic, what Julian confirmed, what remains disputed and how to verify it. Send private discussion references separately. After Reed updates the docs, check that a reader could recover the answer without the handoff. State which revision was visible to you.

**Next review** — Start with the [independent review handoff](doc/planning/review-handoff.md). Check the historical findings and D1–D7 before reopening Q1–Q3 with Julian.
