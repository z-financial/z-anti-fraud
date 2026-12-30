# Product · Transfer risk recommendations

## What the caller can decide

<!-- SUMMARY:START -->
> **Summary**
>
> **V1 · Implemented.** A business service submits a transfer for a risk recommendation. A violation produces `BLOCK` even if other checks lack evidence. `ALLOW` requires at least one applicable rule and a complete set of clear findings. Otherwise the evaluator returns `UNAVAILABLE` without a recommendation. The caller owns execution and its response to an outage.
>
> The amount alone can establish a violation. If the history lookup fails and the amount is within its limit, the evaluator cannot clear the transfer. Treating a failed lookup as empty history would hide activity that could change the decision.
<!-- SUMMARY:END -->

The caller wants a recommendation before moving funds. The evaluator reports the rules that triggered it. It cannot reserve funds, enforce contractual quotas or establish that a transfer settled. See the [responsibility decision](../decisions/transfer-evaluation.md).

### Acceptance cases

Assume a valid transfer between different accounts, a single-transfer limit of 100,000 upstream units and the remaining defaults. Evaluate each case independently.

| History | Amount | Caller receives | Explanation |
| --- | ---: | --- | --- |
| Empty, read succeeds | 100,000 | 200 · ALLOW | Equality clears the amount check and no other limit is exceeded. |
| Read fails | 100,000 | 503 · UNAVAILABLE | Six checks lack evidence. |
| Read fails | 100,001 | 200 · BLOCK | The amount proves a violation. Only that match is reported. |

A caller must distinguish a completed block from an unavailable evaluation. Its own outage response remains outside this specification. These are acceptance examples. See [coverage and limitations](../technical-design/v1.md#evidence-limits) before treating them as executed tests.

[Domain definitions](../domain/transfers.md) · [Decision flow](../technical-design/v1.md) · [API](../risk-api-v1.md)

## Research-only burst policy

<!-- SUMMARY:START -->
> **Summary**
>
> **Decision D3 · Confirmed experiment, unimplemented.** Add a rule for more than eight outgoing transfers by one sender in ten minutes. Include the current submission exactly once. With the seven baseline rules clear, the eighth passes and the ninth produces a block recommendation. The caller retains responsibility for execution. The shipped V1 policy still has seven rules.
<!-- SUMMARY:END -->

For the [controlled comparison](../research/evaluation.md#controlled-change), use small amounts and distinct operations. With seven prior outgoing transfers in the window, the current transfer makes eight. With eight prior transfers it makes nine. Incoming payments do not increase that count. Include a repeated delivery of the current event to check that it cannot increment the count twice.

Use the [existing window convention](../risk-api-v1.md#transfer-history-features) for the proposed boundary fixtures. Place a prior submission exactly ten minutes earlier, then just outside the window. Keep this experiment separate from production quota enforcement.
