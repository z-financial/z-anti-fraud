# Preservation and recovery

The snapshot covers `doc/` at `6048a440ea8edb94ff794a21a7b7b5500021290e`. Archiving a design preserves its history. Check the [decision register](../decisions/README.md) for its current status.

[Inventory](inventory.tsv) maps every original path and Git blob to its reading copy. The directory beneath [6048a44](6048a44/) retains the original layout. Four Markdown copies have navigation edits for moved dependencies, local evidence or a missing figure. The other 76 were transferred unchanged. Text checksums normalize CRLF to LF for Markdown, CSV, TXT and SVG. Binary checksums cover raw bytes.

For exact committed originals, run the following from the repository root with the baseline commit available. Choose an unused destination and extract into a separate directory.

```sh
git archive --format=zip --output=original-docs-6048a44.zip 6048a440ea8edb94ff794a21a7b7b5500021290e -- doc/
```

Include `scripts/` and `src/` in that command if the historical reports need their external code references. The reading copies link to the current checkout for those paths. Exported reports under `output/pdf/` and local measurements under `target/` were outside the requested snapshot.

## Known gaps

- The [older methodology draft](6048a44/research_methodology_project_plan_diagram_updated.md) referenced `anti_fraud_diagrams/research_process_selected.png`. That image was absent at the baseline. The [later proposal](6048a44/anti_fraud_diagrams/Anti_Fraud_Research_Proposal.md) has its own illustration.
- Two local links in the [Demo 1 report](6048a44/anti_fraud_diagrams/Anti_Fraud_Supervisor_Presentation_Review.md) now point to the [evidence note](../research/evaluation.md#local-evidence). Raw results are outside Git.

### Links in historical PDF exports

At `ffe09a8`, 16 of the 17 exports in [output/pdf](../../output/pdf/) contained 22 local links to moved documents. The exports embed absolute paths that stay fixed when Markdown files move. The links are stale. The original files are preserved.

| Former target under `doc/` | Links | Current location |
| --- | ---: | --- |
| Research proposal | 17 | [Proposal](6048a44/anti_fraud_diagrams/Anti_Fraud_Research_Proposal.md) |
| Supervisor presentation | 1 | [Presentation](6048a44/anti_fraud_diagrams/Anti_Fraud_Supervisor_Presentation.md) |
| V2 component and end-to-end designs | 4 | [Designs](6048a44/design/) |

To recover a target, look up its original path in the [inventory](inventory.tsv). Keep the historical PDFs unchanged. For a new edition, regenerate from the source with links to a published revision or include the references directly. Check the exported links on a machine outside the original checkout.
