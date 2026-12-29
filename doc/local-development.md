# Local development

## Run locally with Docker

Start Docker Desktop with Linux containers, then run from the project root:

```powershell
docker compose up --build -d
docker compose logs -f app
```

The build compiles and tests the application using Maven and Java 17 inside Docker.
You do not need Java or Maven installed locally. The runtime runs as a non-root
user. Research datasets are excluded from the image.

The API is available at `http://localhost:8080/api/v1/risk-evaluations` (POST).
See [the API documentation](risk-api-v1.md) for the request format.
There is no home page at `/`.

Compose also starts ClickHouse at `http://localhost:8123`, creates the
`account_asset_movements` table on the first start, and waits for that table
before starting the app. Its data is stored in the `clickhouse-data` Docker
volume and survives `docker compose down`. The initialization SQL follows the
[official ClickHouse image initialization mechanism](https://github.com/ClickHouse/ClickHouse/blob/master/docker/server/README.md#how-to-extend-this-image).
Existing tables are not migrated automatically.

Local ClickHouse credentials are `default` / `local-dev-password`. To customize
them or the host ports, create a `.env` file before starting:

```dotenv
APP_PORT=8080
CLICKHOUSE_HTTP_PORT=8123
CLICKHOUSE_PASSWORD=local-dev-password
TRANSFER_OUT_AMOUNT_24H_LIMIT=500000
TRANSFER_OUT_COUNT_24H_LIMIT=50
TRANSFER_SINGLE_AMOUNT_LIMIT=100000
TRANSFER_OUT_AMOUNT_7D_LIMIT=2000000
TRANSFER_OUT_COUNT_7D_LIMIT=200
TRANSFER_OUT_TARGET_COUNT_24H_LIMIT=20
TRANSFER_IN_SOURCE_COUNT_24H_LIMIT=20
```

Stop the services while keeping database data:

```powershell
docker compose down
```

To also delete the local database data, use `docker compose down --volumes`.

## Monitor the risk API

Start the local stack with the optional monitoring profile:

```powershell
docker compose --profile monitoring up --build -d
```

Open the [Risk API performance dashboard](http://localhost:3000/d/risk-api-performance).
On a fresh Grafana instance, sign in with `admin` / `admin` and follow the
password prompt. Grafana loads the dashboard and its Prometheus data source
from the checked-in provisioning files.

Run `python scripts/test_v1_docker_api.py` to send demo traffic. The charts show
completed risk requests per second across all HTTP statuses, p50/p95/p99
server latency for HTTP 200 responses, and `ALLOW`, `BLOCK`, and `UNAVAILABLE`
results per second. Prometheus scrapes every five seconds. The rate charts
need at least two samples, so rerun the demo if the charts have just started.
See the [Demo 1 test guide](../scripts/DEMO_1_TEST_GUIDE.md) for the CSV report.

[Prometheus](http://localhost:9090/targets) lists the scrape target, which
reads metrics from `/actuator/prometheus` on the app. Set `GRAFANA_PORT` or
`PROMETHEUS_PORT` in `.env` to choose different local ports. Use
`docker compose --profile monitoring down` to stop the full stack and retain
the database and monitoring volumes.

## Run the app image against an existing ClickHouse

If ClickHouse already runs on your host, apply
`src/main/resources/db/clickhouse/account_asset_movements.sql` to its selected
database, then use the following PowerShell commands with Docker Desktop:

```powershell
docker build -t z-anti-fraud:local .
docker run --rm --name z-anti-fraud -p 127.0.0.1:8080:8080 `
  -e CLICKHOUSE_JDBC_URL=jdbc:clickhouse:http://host.docker.internal:8123/default `
  -e CLICKHOUSE_USERNAME=default `
  -e CLICKHOUSE_PASSWORD=your-password `
  z-anti-fraud:local
```

`host.docker.internal` reaches the host from Docker Desktop. For ClickHouse in
another container, attach both containers to the same Docker network and use
its service/container name instead. `localhost` inside the app container refers
to the app container itself.

The current application queries transfer history but does not persist submitted
events yet. A new local database therefore has empty history until populated
through an external ingestion path.
