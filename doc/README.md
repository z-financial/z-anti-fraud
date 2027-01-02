# Documentation map

This directory explains how Z-Anti-Fraud evaluates transfers and why the design works as it does. Start with the abstracts for a quick review. Use the topic pages below to check a rule, follow a request or compare the current implementation with a proposal.

[Topic abstracts](abstracts/topics.md) · [Current work](../CURRENT.md) · [Participants](planning/roles.md) · [Workflow](../workflow/README.md)

| Area | Start here |
| --- | --- |
| [Product](product/README.md) | [Transfer outcomes and acceptance cases](product/transfer-risk.md) |
| [Domain](domain/README.md) | [Transfer identity, units and time windows](domain/transfers.md) |
| [Technical design](technical-design/README.md) | [V1 evaluation](technical-design/v1.md) · [History query](technical-design/v1.md#how-v1-reads-transfer-history) · [V2 proposal](technical-design/v2.md) |
| V1 storage | [ClickHouse or MongoDB](decisions/transfer-evaluation.md#clickhouse-or-mongodb-for-v1-history) · [Simultaneous transfers and retries](technical-design/v1.md#two-transfers-in-one-millisecond) |
| API and setup | [V1 HTTP contract](risk-api-v1.md) · [Local development](local-development.md) |
| [Decisions](decisions/README.md) | [Enforcement](decisions/transfer-evaluation.md) · [RQ2 baseline](decisions/transfer-evaluation.md#rq2-comparison-baseline) · [D1–D7](decisions/transfer-evaluation.md#december-review-decisions) · [D8 activity naming](decisions/transfer-evaluation.md#v2-activity-naming) · [D9 MySQL Inbox](decisions/transfer-evaluation.md#mysql-inbox-after-v20) · [Q1–Q6](decisions/transfer-evaluation.md#deferred-architecture-questions) |
| [Implementation index](implementation-index/README.md) | [V1 Java classes and tests](implementation-index/v1.md) |
| [Research](research/README.md) | [Demo 1 and the evaluation plan](research/evaluation.md) |
| [Planning](planning/README.md) | [Completeness review](planning/review-handoff.md) · [Migration queue](planning/migration.md) · [Release review](planning/release.md) |
| [Archive](archive/README.md) | [Historical reconciliation](archive/reconciliation.md) · [Inventory](archive/inventory.tsv) · [Recovery](archive/recovery.md) |
