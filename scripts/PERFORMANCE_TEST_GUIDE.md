# Check ClickHouse data and run the 10k test

Open the terminal for the running `clickhouse` container in Docker Desktop,
then log in to the ClickHouse SQL console.

```sh
clickhouse-client --user "$CLICKHOUSE_USER" --password "$CLICKHOUSE_PASSWORD" --database "$CLICKHOUSE_DB" --multiquery
```

## Check row count and distribution

Paste the following into the ClickHouse SQL console. Type `exit` to return
to the container's shell when finished.

```sql
-- Total rows, logical transfers, accounts and history range.
SELECT count() AS movement_rows, uniqExact(operation_id) AS transfers,
       uniqExact(account_id) AS accounts, min(event_time) AS earliest_utc,
       max(event_time) AS latest_utc
FROM account_asset_movements FINAL;

-- OUT / IN distribution.
SELECT event_type, count() AS rows
FROM account_asset_movements FINAL GROUP BY event_type ORDER BY event_type;

-- Outgoing transfers per UTC day, with amounts in EUR cents.
SELECT toDate(event_time) AS day_utc, count() AS transfers,
       sum(amount) AS amount_cents
FROM account_asset_movements FINAL
WHERE event_type = 'money_movement.transfer.out'
GROUP BY day_utc ORDER BY day_utc;

-- Sender groups for the default 10,000-account seed.
WITH toUInt32(extract(account_id, 'account-([0-9]+)$')) AS account_number
SELECT multiIf(account_number < 1000, 'busy',
               account_number < 4000, 'regular', 'sparse') AS sender_group,
       uniqExact(account_id) AS active_senders, count() AS transfers,
       round(100.0 * count() / sum(count()) OVER (), 2) AS percent
FROM account_asset_movements FINAL
WHERE event_type = 'money_movement.transfer.out'
GROUP BY sender_group ORDER BY transfers DESC;

-- Current table storage, including indexes.
SELECT formatReadableSize(sum(bytes_on_disk)) AS table_size
FROM system.parts
WHERE active AND database = currentDatabase() AND table = 'account_asset_movements';
```

The current seed contains **1,000,000 movement rows**, representing **500,000
transfers**, with 500,000 OUT and 500,000 IN rows. History spans eight days.
Each transfer contributes one OUT row and one IN row.

Sender groups cover account numbers 0–999 (busy), 1000–3999 (regular), and
4000–9999 (sparse). Expected transfer shares are approximately **70% / 25% / 5%**.
The group query counts outgoing transfers and reports active senders.
Queries use `FINAL` to deduplicate delivery retries.

## Run 10,000 API requests against the existing history

Open PowerShell on your computer and run the following.

```powershell
cd D:\TestProgram\Java\JavaEE\z-anti-fraud
docker compose --profile monitoring up -d
python scripts/test_v1_performance.py --requests 10000 --warmup 500 --concurrency 1
```

This sends 500 warm-up requests followed by 10,000 measured requests. The runner
uses `target/performance-v1/seed-manifest.json` to align request event times with
the seeded history. API evaluations currently use a fixed history snapshot.

- `target/performance-v1/results.csv` contains exactly one row per measured
  request, including transaction details, latency, alerts, recommendation and errors.
- `target/performance-v1/summary.json` contains throughput, client p50/p95/p99,
  outcome counts and the Grafana link for the measured interval.

The CSV is saved on your computer at
`D:\TestProgram\Java\JavaEE\z-anti-fraud\target\performance-v1\results.csv`.
Open it from the project-root PowerShell session with the following command.

```powershell
Invoke-Item .\target\performance-v1\results.csv
```

Warm-up requests are excluded from the CSV and client summary statistics.
Grafana shows server latency for HTTP 200 responses, and its rolling windows
may include warm-up traffic near the start. Reusing the output folder replaces
its previous CSV and summary.

To test ten concurrent requests and save a separate report, run the following.

```powershell
python scripts/test_v1_performance.py --concurrency 10 --output target/performance-v1-concurrency-10
```

## Check Prometheus and Grafana

1. Open [Prometheus targets](http://localhost:9090/targets) in your browser.
   The `risk-api` target should show **UP**. It scrapes `app:8080/actuator/prometheus`
   every five seconds.
2. Open [Prometheus](http://localhost:9090) and execute `up{job="risk-api"}`.
   A value of **1** means the latest scrape succeeded.
3. Open the [raw application metrics](http://localhost:8080/actuator/prometheus)
   to inspect the exported request metrics and `risk_evaluation_results_total` counter.
4. Open the [Grafana dashboard](http://localhost:3000/d/risk-api-performance/risk-api-performance)
   to view throughput, p50/p95/p99 server latency and API outcomes during the run.

For a completed test, open the `grafanaUrl` saved in
`target/performance-v1/summary.json`. It selects that test's measured time range.

## Recreate the seed when needed

Run this in the same PowerShell session on your computer.

```powershell
python scripts/seed_v1_performance_data.py
```

This **truncates `account_asset_movements`** and inserts one million new movement
rows in batches. It also refreshes the seed manifest and storage measurement.
