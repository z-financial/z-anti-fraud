# From discussion to an agreed design

[Workflow home](README.md) · [Handoff](templates/handoff.md) · [Decision](templates/decision.md)

## Roles

The owner decides scope and contested trade-offs. The design reviewer challenges assumptions and compares alternatives using the documentation. The engineer maintains the published design, checks actual behavior and records verification limits. One person can fulfill multiple roles.

## Exchange a handoff

Use the [local mailbox](mailbox/guide.md) when participants share a checkout. A letter in a conversation preserves context, but the recipient may have no way to find it. Registering the request and location lets the recipient find outstanding work without duplicating whole conversations or asking the owner to relay every message. The trade-off is that each participant must check mail and have access to the material.

Use the [handoff template](templates/handoff.md) for the substance of the exchange, including when a [fallback channel](mailbox/guide.md#when-access-is-limited) is needed. A completed handoff can still leave a design choice open.

## Capture a discussion

1. State the question and version. Check the owning page, effective decisions and rejected alternatives. Reuse the thread of an existing issue when the scope matches.
2. Preserve only necessary evidence privately. Record date, speaker, location, scope and completeness. Distinguish full text, excerpt, summary and unavailable material. Do not reconstruct quotations. If the project uses source numbers, check existing and reserved numbers before assigning one. Mark uncertain references pending.
3. Separate the owner’s explicit decision from suggestions and unresolved alternatives. Record a consequential choice with a [decision record](templates/decision.md). Retain objections, constraints and the exact scope replaced.
4. Update the product rule, technical design, contract, implementation index and verification plan wherever the outcome changes them. Refresh affected abstracts and current work. A significant decision is ready for handoff when a reader can [recover the reasoning](standard.md#independent-understanding) from the shared pages. Use a private source to investigate a gap, then add the shareable conclusion or record the uncertainty.
5. Return the change set, evidence, untested paths and outstanding questions. Record review findings separately from acceptance of the underlying decision. Follow the actual permissions for implementation and publication.

## Resolve disagreements

| Question | Authority and escalation |
| --- | --- |
| What did the participants say? | Verify the original discussion privately. Mark inaccessible or partial material. |
| What should the system do? | Read the current specification and effective decisions. Present conflicting evidence and consequences to the owner. |
| What actually runs? | Ask the engineer for the relevant code, configuration and observed behavior at a named revision. |
| What effect was measured? | Use a reproducible result with its workload, environment and limitations. |

Use separate fields for **decision** (open, proposed, confirmed, deferred, rejected, superseded), **implementation** (planned, partial, implemented) and **evidence** (untested, tested, validated under stated conditions, needs revision). A confirmed design can still be unimplemented. Record the affected version and replacement when a choice changes.
