# Product · Capability name

## User outcome

<!-- SUMMARY:START -->
> **Summary**
>
> State the version and status. Explain who needs a result, what triggers it, the rule that determines the outcome, the most important exception and who acts next.
<!-- SUMMARY:END -->

### Scope and requirements

Identify the actor, problem, observable result, exclusions and success measure. Record each rule once. Explain units, thresholds and ownership. Link the domain definitions, controlling decision and technical design.

### Acceptance

| Given | When | Expected outcome | Side effect to exclude |
| --- | --- | --- | --- |
| Normal state | Valid action | Observable result | Unintended change |
| Exact boundary | Action at limit | Inclusive or exclusive outcome | Off-by-one behavior |
| Missing dependency | Action during failure | Caller response and responsibility | Unsafe assumption |

### Open questions

Record the unresolved scope, decision owner and affected scenarios. Repeat the topic structure for another independent outcome.
