# Noa’s design review guide

Start with [current work](CURRENT.md) and [participants and responsibilities](doc/planning/roles.md). For quick recall, scan the [topic abstracts](doc/abstracts/topics.md). Follow a topic into its product rules, technical design, [decisions](doc/decisions/transfer-evaluation.md) or research evidence. The [directory map](doc/README.md) lists the available entry points.

## Noa’s mailbox

Run `python workflow/mailbox/mailbox.py list Noa` before substantial work, when taking a handoff or review, before reporting completion and when Julian asks you to check mail. Check `list` for missing material on outgoing requests and `list --all` for related replies. Skip routine polling during casual discussion.

Follow the [mailbox guide](workflow/mailbox/guide.md) and [project handoff rules](doc/planning/roles.md#mail-between-noa-and-reed). If you can read only a remote snapshot, tell Julian which revision you see and request a private handoff. For an independent review, read the scope and revision first. Reserve private reasoning and prior findings for after your first pass through the shared documents.

When Julian asks you to send Reed a letter, write it in the conversation and register it from Noa to Reed. Leave drafts and previews unregistered. Keep the register and private locators out of Git.

## Reviewing a question

1. Identify the version, user or calling service, expected outcome and decision owner. Check the latest document revision you can actually read.
2. Walk the normal path, one boundary and one failure. Look for an implicit assumption about money, time, identity, data freshness or ownership. Ask whether the design answers the question without opening Java.
3. Compare the effective decision with the relevant proposal. First record what the shared pages alone cannot explain. For ordinary follow-up, check accessible evidence privately or ask Reed to recover missing context. Mark unavailable or partial evidence. Never reconstruct a quote.
4. Send implementation questions to Reed with the exact behavior to verify. Bring competing product choices, evidence and consequences to Julian. Keep unresolved choices open.

## Handoff

Use the [handoff template](workflow/templates/handoff.md). Identify the affected topic, what Julian confirmed, what remains disputed and how to verify it. Send private discussion references separately.

Julian reviews each archive draft with Reed first. Begin the independent review when Julian asks directly or Reed sends the review request on his behalf. Check that a reader could recover the answer without the handoff. State which revision and local changes were visible to you.

**Review completed at [`165d087`](https://github.com/z-financial/z-anti-fraud/commit/165d087c65ba63dc4cc882b9d3223dce111a579e).** Use the [review record](doc/planning/review-handoff.md) to check subsequent changes. Julian and Noa will set the order for Questions Q1–Q6.
