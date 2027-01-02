# Review and maintenance

[Workflow home](README.md) · [Standard](standard.md)

## Before handing off

- Read the diff and inventory new files. Confirm that examples, archives and generated views contain only material appropriate to their audience.
- Run `python workflow/scripts/abstracts.py --check` and `git diff --check`. Check relative links, heading anchors, case, figures and any archive inventory. Confirm that code links still identify the intended behavior. Inspect untracked files separately.
- For mailbox changes, run `python workflow/mailbox/test_mailbox.py -v`. Confirm that Git ignores the [local register](mailbox/guide.md#first-use) and that exports omit the entire private directory. Use temporary copies for test letters.
- Walk a normal path, a boundary and a failure. Check relevant tests when behavior changes. List tests actually executed and distinguish unverified cases. Do not infer measured performance from design targets.
- Ask a reviewer to find the controlling rule, explain its rationale and identify one uncertainty from the documents alone. Report the visible revision and any differences from the engineer’s checkout.

## Knowledge completeness review

Use only the shared documentation for the first pass. Record the visible revision. Choose a significant decision and reconstruct the original objective, alternatives, constraints, reason for the choice and any later replacement. Explain what is implemented, what was tested and what remains undecided. Follow one example through a boundary or failure.

If the reader needs a private conversation, source-code reconstruction or a contributor's memory, record the missing fact and the page that should explain it. The maintainer can then check private evidence and revise the owning page. Repeat the check without that evidence. Where evidence is unavailable, state the limit and its impact instead of guessing.

Report documentation gaps separately from open design choices. A deferred question is adequately documented when a reader can explain the competing options, consequences and remaining evidence needed to decide.

## When something changes

| Change | Update |
| --- | --- |
| Product scope or exception | Product behavior, acceptance, impacted design and decision status |
| Contract or algorithm | Technical flow, affected consumer rules, examples and tests |
| Refactor only | Broken implementation pointers and version evidence |
| New experiment | Method, measured outcome, limits and affected conclusions |
| Superseded choice | Old and new records, affected topics and current work |

Regenerate summaries whenever the source abstracts change. A review may accept the accuracy of a record while leaving the described choice open.

## Before publishing

Agree on the audience and file list for each release. Keep internal guides and participant details in development unless explicitly included. Review links, examples and generated summaries in the exported copy. Check source repository access and history separately. When sharing the workflow on its own, verify that every example, template and guide works without the adopting project's files.
