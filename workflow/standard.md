# Documentation standard

[Workflow home](README.md) · [Product](templates/product.md) · [Technical design](templates/technical-design.md)

## Independent understanding

Every significant decision must be recoverable from the shared knowledge base without the original conversation. Contributors may have different access to prior discussions. A reference to a private message can help an investigator, but readers need the reasoning in the maintained pages.

Describe the original problem, objective and constraints. State the decision, scope, owner role and rationale. Explain which alternatives were rejected and why, which remain proposals and what implementation or experiment changed the understanding. Link superseded choices to their successors. Preserve unresolved disagreements, missing evidence and the reason for each deferral.

Use the [decision template](templates/decision.md) and link to owning topics for detail. Keep original conversations, private identifiers and sensitive material outside the shared repository. When evidence cannot be shared, give a safe account of what it establishes and what remains uncertain.

## Reading layers

| Layer | Content | Reader’s goal |
| --- | --- | --- |
| L0 | Topic title, one-line purpose, status and link | Find the question |
| L1 | Abstract for each substantial topic | Recall the decision, rationale, flow and exception |
| L2 | Full design, contract, examples, diagrams and acceptance | Review or implement |
| L3 | Decisions, original references, test results and limitations | Resolve uncertainty |

A document may own several topics. Write an abstract under each independently useful heading. A simple subject may take a paragraph. A complex one may need several linked subtopics. **There is no word limit.** A collection of abstracts in a single document can exceed 1,000 words if necessary. Keep steps that change the outcome. Move detailed examples, field catalogs and repeated background into L2.

## READMEs

**Project README.** Explain what the project does, who uses it and any limitation that affects a first run. Give the prerequisites, the shortest working startup instructions, a way to verify success and how to stop the service when applicable. Link to configuration, examples, tests and the documentation map.

**Directory README.** Open with a short paragraph describing what belongs here and when a reader would use it. Follow it with a list or table linking directly to the contents. Include status or version when it helps readers choose. Keep detailed rules, procedures, evidence and generated abstracts in named pages.

Keep the index in the directory README while it is easy to scan. If the list grows long or needs its own grouping, move the full list to `INDEX.md` and link to it from the introduction. Maintain the full list in one place.

## One maintained copy

Write the abstract in the owning Markdown file. The generator collects it into a separate overview. Put a unique, plain-language level-two heading immediately before each block. Inside the markers, start a Markdown blockquote with `> **Summary**`. Use `> ` before each line of text and `>` alone between paragraphs. The quote bar shows where the abstract ends in preview. Leave a blank line after the closing marker before the details. The overview keeps the text and omits the label and quote bar. Keep links, figures, examples and nested headings outside the block so relative references stay valid.

```markdown
## When a reservation expires

<!-- SUMMARY:START -->
> **Summary**
>
> **Proposed.** The owner releases an expired reservation once. Repeating
> the expiry event leaves availability unchanged. This protects inventory
> when a delivery is retried.
<!-- SUMMARY:END -->

### Failure and retry cases
```

Run from the repository root after changing topics.

```sh
python workflow/scripts/abstracts.py
python workflow/scripts/abstracts.py --check
```

Use `--docs path/to/docs` for another root. The script scans Markdown under that root except README files and the top-level `archive/` and `abstracts/` directories. It writes only `abstracts/topics.md`. The check command reads without writing. Review the generated diff before sharing it.

## Quality threshold

A product reader should know who needs the outcome, what can change it and who acts next. A technical reviewer should be able to walk inputs through dependencies, state changes and failures without reading the implementation. A developer should be able to locate the critical entry point and test. Keep exact field tables in the contract. Link to it from the design.

Keep status and version visible. Define identifier prefixes in the decision register. Spell out the type and status in summary labels so each topic also makes sense in the overview. Identify the intended behavior, observed implementation and measured results separately. When they disagree, document the difference and assign the unresolved question. Keep operational examples synthetic and private references outside public pages.
