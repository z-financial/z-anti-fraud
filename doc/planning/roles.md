# Who works on Z-Anti-Fraud

Development reference · [Current work](../../CURRENT.md) · [Release review](release.md)

| Participant | Role | Responsibility |
| --- | --- | --- |
| Julian | Human project owner | Sets product and research scope, decides trade-offs and confirms or defers disputed choices. [Deferred questions](../decisions/transfer-evaluation.md#deferred-architecture-questions) |
| Noa | AI design reviewer in ChatGPT | Reviews the product and technical documents, tests assumptions and identifies missing or conflicting evidence. [Review guide](../../NOA.md) |
| Reed | AI engineering assistant in Codex | Maintains the documents, checks code and tests at a stated revision, and implements agreed changes within scope. [Engineering guide](../../AGENTS.md) |

## How a question moves

1. Noa starts with the [abstracts](../abstracts/topics.md), then checks the relevant specification and decision. If the shared pages cannot explain a significant decision, Noa records the gap before seeking more evidence. Reed can check available private sources and add the missing reasoning or document its limits. Noa repeats the check using only the shared pages.
2. Reed checks any question about actual behavior against the relevant version, using the [implementation index](../implementation-index/v1.md). A finding about what runs cannot settle what the product should do.
3. Julian resolves the choice or leaves it open. Reed records the outcome in the owning documents and refreshes the abstracts. Noa checks whether the documents now answer the question on their own.

Use the [handoff](../../workflow/templates/handoff.md) when switching tools or readers. Include the revision each participant could see. Keep private discussion references outside the repository.

## Example

Noa compared the startup and live-update proposals. Julian agreed to [test both configurations](../decisions/transfer-evaluation.md#rq2-comparison-baseline). Reed checked the V1 implementation and recorded the [membership behavior](../technical-design/v2.md#counterparty-compatibility) and the deferred responsibility boundary.
