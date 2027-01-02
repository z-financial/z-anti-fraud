# Technical design

These documents trace a request through the service, including its dependencies and failure paths. Start with V1 for current behavior or V2 to review proposed changes.

| Scope | Status | Read when |
| --- | --- | --- |
| [V1 evaluation](v1.md) | Implemented at `6048a44` | Tracing a request, rule priority or a missing history result |
| [V1 history query](v1.md#how-v1-reads-transfer-history) | Implemented | Checking account and time windows, simultaneous transfers and duplicate deliveries |
| [V1 API](../risk-api-v1.md) | Existing contract | Looking up exact wire types, errors, rule keys and configuration defaults |
| [V2 events, activities and features](v2.md#events-activities-and-features) | Confirmed names · Planned implementation | Tracing one submission through two activities or comparing V1 and V2 fields |
| [V2 configuration](v2.md) | Planned experiments | [Routing](v2.md#routing-and-dependencies), [counterparty compatibility](v2.md#counterparty-compatibility), [concurrent reads](v2.md#concurrent-counterparty-observations) and [snapshot verification](v2.md#snapshot-verification) |
| [Event synchronization](v2.md#event-synchronization) | Planned direct writes in V2.0 | Checking retry behavior, conflict detection and the future MySQL Inbox |

Use the [implementation index](../implementation-index/v1.md) to locate critical code. The [archive](../archive/README.md) retains earlier component designs.
