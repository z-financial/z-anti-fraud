# Z-Anti-Fraud

Z-Anti-Fraud is a research prototype for evaluating transfer risk before money moves. A payment service submits a transfer and receives an `ALLOW` or `BLOCK` recommendation. If the evaluator lacks enough information to decide, it returns `UNAVAILABLE`. The payment service decides what to do next.

V1 uses Java 17, Spring Boot and seven rules that check the transfer amount and recent account activity. It reads history from ClickHouse. A fresh database starts empty, and submitting a transfer for evaluation does not add it to history.

## Run locally

Start Docker Desktop with Linux containers and Docker Compose available. From the repository root, run

```sh
docker compose up --build -d
```

Docker builds the application and starts ClickHouse and the API. Java and Maven run inside Docker.

1. Open [the health endpoint](http://localhost:8080/actuator/health) and wait for `"status":"UP"`. If the service is still starting, check `docker compose logs app`.
2. Send the [example JSON request](doc/risk-api-v1.md#example-request) to `POST http://localhost:8080/api/v1/risk-evaluations` with `Content-Type: application/json`.

To stop both services and keep the database, run

```sh
docker compose down
```

## Documentation

| Start here | Links |
| --- | --- |
| Configure and test | [Ports and settings](doc/local-development.md) · [Monitoring](doc/local-development.md#monitor-the-risk-api) · [Test guides](scripts/README.md) |
| Use the API | [V1 contract](doc/risk-api-v1.md) · [Acceptance cases](doc/product/transfer-risk.md#acceptance-cases) |
| Understand the design | [Documentation map](doc/README.md) · [Topic abstracts](doc/abstracts/topics.md) |
| Contribute | [Current work](CURRENT.md) · [Roles](doc/planning/roles.md) · [Reusable workflow](workflow/README.md) |
