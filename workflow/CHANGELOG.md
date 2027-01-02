# Workflow changes

## 1.5

Add a [local mailbox](mailbox/README.md) for discovering requests and tracking replies across conversations. The [handoff template](templates/handoff.md) still works without a shared checkout. To adopt the mailbox, copy the tool and its ignore rules without local data, follow [first use](mailbox/guide.md#first-use) and add the check commands to both participants’ guides.

## 1.4

Show each summary as a labeled blockquote in Markdown preview. Update the generator before adopting the [new format](standard.md#one-maintained-copy) in product, technical and decision pages. Existing plain summaries still work. The generated overview keeps the same text.

## 1.3

Make significant decisions understandable from the shared repository alone. Add a completeness review and expand the decision template. When revisiting an older topic, restore missing rationale and evidence limits without importing private exchanges.

## 1.2

Distinguish the project overview and quick start from directory introductions and indexes. Add a separate index only when the list becomes difficult to scan. Existing topic files and abstract generation stay unchanged.

## 1.1

Reserve READMEs for navigation. Move any marked topics in READMEs to named pages before regenerating. The generator now skips READMEs and writes `abstracts/topics.md`. Update links and replace the old generated README with a link to the collection. Setup now covers local roles and release review.

## 1.0

Initial reusable edition. Covers layered topic abstracts, product and technical writing, selective implementation links, discussion handoff, evidence review and migration from an existing documentation tree.

For later revisions, record the change, affected templates and any action required in adopting repositories. Keep project milestones in the adopting project’s own status file.
