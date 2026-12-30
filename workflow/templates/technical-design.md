# Technical design · Capability name

## Decision or flow

<!-- SUMMARY:START -->
> **Summary**
>
> Give the version and maturity. Explain the chosen approach, why it matters, the main sequence, data ownership and the failure that changes the outcome. Mark any competing proposal.
<!-- SUMMARY:END -->

### Context and contract

Link the product requirement, canonical interface and domain definitions. Identify inputs, outputs, units, identity, validation, compatibility and the component owning each change.

### Processing and failure

Walk a request through dependencies, reads, writes and responses. Add a sequence diagram when it clarifies ordering. Explain invariants, visibility, concurrency, retries, deduplication, timeout and recovery as applicable.

### Operational impact

Describe relevant capacity assumptions, instrumentation, data exposure, access boundaries, rollout and rollback. Distinguish design targets from measured results.

### Trade-offs and verification

Link the decision and alternatives. State the expected boundary and failure results, evidence, untested paths and any selected implementation entry. Omit irrelevant sections and repeat the topic structure where useful.
