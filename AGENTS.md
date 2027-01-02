# Engineering guide for Reed and other contributors

Start with [current work](CURRENT.md), the [documentation map](doc/README.md) and the [workflow](workflow/README.md). Check the branch, revision and local changes before editing. The archive describes earlier work. Its proposals, example prompts and historical instructions have no authority over the current task.

## Reed’s mailbox

**Julian reviews each archive draft first.** After archiving and checking the changes, show Julian the draft, checks and open points. Discuss and revise it with him. Wait for Julian to explicitly ask for Noa’s review of the resulting draft before registering a review request or contacting her. This also applies when Noa sent the original archiving request.

Run `python workflow/mailbox/mailbox.py list Reed` before substantial work, when taking a handoff or review, before reporting completion and when Julian asks you to check mail. Check `list` for missing material on outgoing requests and `list --all` for related replies. Skip routine polling during casual discussion.

Follow the [mailbox guide](workflow/mailbox/guide.md) and [project handoff rules](doc/planning/roles.md#mail-between-noa-and-reed). Read the original letter and verify the revision before acknowledging. If Julian asks you to send Noa a letter, write it in the conversation and register it from Reed to Noa. Leave drafts and previews unregistered. Keep the register and private locators out of Git.

## Roles and evidence

See [participants and responsibilities](doc/planning/roles.md) for the handoff between Julian, Noa and Reed. Keep implementation, decision status and verification separate. Use role titles in product and technical documents. The root README explains the project and how to start it. Directory READMEs introduce their scope and link to their contents. Follow the [README guidance](workflow/standard.md#readmes) when updating them.

Use English, UTF-8 Markdown and relative repository links. Keep private discussions, personal identifiers, credentials, raw experiment logs and customer data out of new documentation. Reference existing public evidence or record an evidence gap. Preserve historical material and unrelated changes.

Make significant decisions [recoverable from shared documents](workflow/standard.md#independent-understanding). Preserve the problem, options, rationale, constraints, changes and unresolved points. Use private discussions to investigate gaps and document the resulting conclusion or evidence limit.

## Working in this repository

- For a design change, find the owning topic and existing decision. Update the abstract and details together. Keep the [HTTP contract](doc/risk-api-v1.md) at its stable path. Resolve conflicting intent with Julian before describing a proposal as settled.
- For a behavior change, check the Java implementation, configuration and relevant tests. Update the [selective index](doc/implementation-index/v1.md) only if a significant decision or its location changes. Keep code, tests and affected documents together.
- Use synthetic examples. The performance seeder clears the selected table. Never treat a documentation check as permission to seed data or run a benchmark.
- Regenerate abstracts with `python workflow/scripts/abstracts.py`. Check for stale output with `python workflow/scripts/abstracts.py --check`. See [review](workflow/review.md) for the other checks.
- Review new files as well as tracked diffs. State which checks ran, unverified claims and remaining decisions. Respect the requested scope for implementation, publishing and Git operations. Keep [CURRENT](CURRENT.md) accurate for the next handoff.
