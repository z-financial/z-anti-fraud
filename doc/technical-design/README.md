# Technical design

These documents trace a request through the service, including its dependencies and failure paths. Start with V1 for current behavior or V2 to review proposed changes.

| Scope | Status | Read when |
| --- | --- | --- |
| [V1 evaluation](v1.md) | Implemented at `6048a44` | Tracing a request, rule priority or a missing history result |
| [V1 API](../risk-api-v1.md) | Existing contract | Looking up exact wire types, errors, rule keys and configuration defaults |
| [V2 configuration and synchronization](v2.md) | Planned experiments | Checking [counterparty compatibility](v2.md#counterparty-compatibility), startup and live activation |

Use the [implementation index](../implementation-index/v1.md) to locate critical code. The [archive](../archive/README.md) retains earlier component designs.
