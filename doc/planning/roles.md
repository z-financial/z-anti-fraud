# Who works on Z-Anti-Fraud

Development reference · [Current work](../../CURRENT.md) · [Release review](release.md)

| Participant | Role | Responsibility |
| --- | --- | --- |
| Julian | Human project owner | Sets product and research scope, decides trade-offs and confirms or defers disputed choices. [Open decisions](../decisions/transfer-evaluation.md#open-choices) |
| Noa | AI design reviewer in ChatGPT | Reviews the product and technical documents, tests assumptions and identifies missing or conflicting evidence. [Review guide](../../NOA.md) |
| Reed | AI engineering assistant in Codex | Maintains the documents, checks code and tests at a stated revision, and implements agreed changes within scope. [Engineering guide](../../AGENTS.md) |

## How a question moves

1. Noa starts with the [abstracts](../abstracts/topics.md), then checks the relevant specification and decision. If intent is unclear, Noa searches accessible discussions and lists the evidence, gaps and consequences for Julian. No code review is required for this step.
2. Reed checks any question about actual behavior against the relevant version, using the [implementation index](../implementation-index/v1.md). A finding about what runs cannot settle what the product should do.
3. Julian resolves the choice or leaves it open. Reed records the outcome in the owning documents and refreshes the abstracts. Noa checks whether the documents now answer the question on their own.

Use the [handoff](../../workflow/templates/handoff.md) when switching tools or readers. Include the revision each participant could see. Keep private discussion references outside the repository.

## Example

The V2 drafts disagree on [when a policy takes effect](../technical-design/v2.md#when-configuration-takes-effect). Noa can explain the two proposals. Reed can check what an existing build supports. Julian decides whether the experiment requires uninterrupted activation. That choice remains open.
