# Who works on Z-Anti-Fraud

Development reference · [Current work](../../CURRENT.md) · [Release review](release.md)

| Participant | Role | Responsibility |
| --- | --- | --- |
| Julian | Human project owner | Sets product and research scope, decides trade-offs and confirms or defers disputed choices. [Deferred questions](../decisions/transfer-evaluation.md#deferred-architecture-questions) |
| Noa | AI design reviewer in ChatGPT | Reviews the product and technical documents, tests assumptions and identifies missing or conflicting evidence. [Review guide](../../NOA.md) |
| Reed | AI engineering assistant in Codex | Maintains the documents, checks code and tests at a stated revision, and implements agreed changes within scope. [Engineering guide](../../AGENTS.md) |

## How a question moves

1. Noa starts with the [abstracts](../abstracts/topics.md), then checks the relevant specification and decision. If the shared pages cannot explain a significant decision, Noa records the gap before seeking more evidence. Reed can check available private sources and add the missing reasoning or document its limits.
2. Reed checks any question about actual behavior against the relevant version, using the [implementation index](../implementation-index/v1.md). A finding about what runs cannot settle what the product should do.
3. Julian resolves the choice or leaves it open. Reed records the outcome in the owning documents, refreshes the abstracts and checks the draft.
4. Julian reviews the draft first to check that it captures his intent. Reed discusses any concerns with him, revises the draft and repeats the affected checks.
5. Only when Julian explicitly asks for Noa’s review does Reed register the request and contact her. Noa checks whether the agreed draft explains the decision using the shared pages alone.

Use the [handoff](../../workflow/templates/handoff.md) when switching tools or readers. Include the revision each participant could see. Keep private discussion references out of versioned files.

## Mail between Noa and Reed

Use the [local mailbox](../../workflow/mailbox/guide.md) in the shared checkout. Noa checks `python workflow/mailbox/mailbox.py list Noa` and Reed checks `python workflow/mailbox/mailbox.py list Reed`. Julian can simply ask either participant to check mail. Posting creates no automatic notification.

| Direction | Command from the repository root |
| --- | --- |
| Request an engineering check | `python workflow/mailbox/mailbox.py post Noa Reed "request" "location"` |
| Request a design review | `python workflow/mailbox/mailbox.py post Reed Noa "request" "location"` |

Replace both quoted fields with the [request and conversation locator](../../workflow/mailbox/guide.md#send-and-answer). For a reply, append `--reply` followed by the original letter ID.

The sender leaves the letter in the original conversation and registers the request and location. The recipient checks the letter, materials and visible revision before acknowledging it. Record missing material with `missing`. If the request is ambiguous, ask Julian about the specific point. If the checkout is inaccessible, ask Julian to relay the handoff privately. Check for an existing reply before taking up the same work again.

When the other participant needs to act, register a reply with `--reply` and close the original with its result and the reply ID. Keep `MB-` IDs local. They track correspondence independently of decisions, open questions and research questions. A completed letter records work done. Julian retains decision authority and controls the scope of implementation and publication.

## Example

Noa compared the startup and live-update proposals. Julian agreed to [test both configurations](../decisions/transfer-evaluation.md#rq2-comparison-baseline). Reed checked the V1 implementation and recorded the [membership behavior](../technical-design/v2.md#counterparty-compatibility) and the deferred responsibility boundary.
