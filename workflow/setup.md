# Project setup

[Workflow home](README.md) · [Migration](migration.md)

## Adopt in another project

1. Copy the versioned contents of `workflow/`, including the mailbox ignore rules. Exclude `mailbox/.local/` and any other private files. Identify the existing documentation root, authoritative contracts, owners, language, audience and private storage. Reuse existing paths when they already serve the purpose.
2. Follow [migration](migration.md) before reorganizing older documents. Record the source revision, local changes and unresolved evidence gaps.
3. Create the [entry points](#what-to-put-in-the-entry-points) and a directory map. Name the people or agents fulfilling each role. Put private discussions and restricted artifacts in approved storage outside the shareable tree.
4. Choose one consequential user scenario. Write a [product specification](templates/product.md), [technical design](templates/technical-design.md) and [selective implementation index](templates/implementation-index.md). Use the [worked example](examples/inventory-reservation.md) to check the level of detail.
5. Apply the [documentation standard](standard.md), generate the abstracts, and perform the [independent review](review.md). Migrate remaining topics in small groups.

## Suggested layout

```text
AGENTS.md                  Engineering entry point
NOA.md                     Design reviewer entry point, rename for the project
CURRENT.md                 Current version, decisions needed and next review
README.md                  Project overview, quick start and documentation links
doc/
  README.md                Documentation scope and directory map
  abstracts/topics.md      Generated topic collection
  product/                 Scenarios, requirements and acceptance
  domain/                  Identity, terminology, units and invariants
  technical-design/        Current flows and explicitly labeled proposals
  decisions/               Effective choices, open questions and replacements
  implementation-index/    Important choices mapped to source and tests
  research/                Experiments and evidence limits where relevant
  planning/                Scope, dependencies and next steps
    roles.md               Local participants, authority and handoffs
    release.md             Proposed audiences and publication checks
  archive/                 Historical material, inventory and recovery
workflow/                  Reusable process, templates, example and tooling
```

Introduce each documentation directory with a [README and index](standard.md#readmes). Empty directories disappear from Git. Keep established API paths available. Rename roles and directories to match local conventions.

## What to put in the entry points

| File | Essential content |
| --- | --- |
| Roles | Who fills each role, human or AI, decision authority and where to take unresolved questions. Use role titles in shareable specifications. |
| Engineering guide | Repository scope, language, branch and revision checks, how to test, sensitive data boundaries, document updates and reporting |
| Reviewer guide | Where to start, what to read, which authority resolves each question, how to flag contradictions without reading code |
| Status | Last inspected revision, implemented behavior, pending choices, evidence limits, next reviewer and links |
| Project README | Purpose, audience, prerequisites, first run, expected result and links to further guidance |
| Directory README | Purpose, scope and a short index of the contents or a link to a larger index |

Configure each participant with the repository, branch and entry point they can read. Verify access by asking for the same topic and revision. If a reader has only a snapshot, state its revision and any unsynchronized work. Keep project identity and preferences in configuration. Keep durable knowledge in versioned documents.

For participants sharing a checkout, follow [mailbox setup](mailbox/guide.md#first-use). Put each participant’s check command and the agreed fallback channel in their entry point. Exclude local mail from build contexts and exports. A shared remote alone cannot carry the local register.

## Adoption test

Ask a reader who missed the discussions to explain the main flow, an exception, the rationale and one unresolved question. Ask an engineer to find the corresponding implementation and test. Repair the navigation or topic wherever either reader gets stuck.
