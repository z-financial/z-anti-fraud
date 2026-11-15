# V1 synthetic transfer fixtures

For running the 200-case test against the local API and reading its CSV, see the
[Demo 1 test guide](DEMO_1_TEST_GUIDE.md).

Run from the repository root with Python 3.10 or newer. No packages, running app,
or database are needed to generate the files:

```powershell
python scripts/generate_v1_test_data.py
```

The default output is `target/synthetic-v1` (already ignored by Git). Generation
checks every scenario's declared history totals and matched rules before writing.
Identical arguments produce identical files. Use `--overwrite` to replace an
existing output, `--run-id run-002` to namespace another run, `--as-of` to change
the fixed evaluation clock, or `--seed` to vary the demo transfers. The default
seed is `20261110`. The script does not connect to any service.

| File | Purpose |
| --- | --- |
| `schema.sql` | Copy of the application's ClickHouse table definition. |
| `seed.sql` | Insert historical OUT and IN legs, including intentional redeliveries. |
| `history.jsonl` | The same seed rows in ClickHouse JSONEachRow format. |
| `requests.jsonl` | One native `/api/v1/risk-evaluations` request per line. |
| `expected.jsonl` | Case descriptions, expected features, actions, alert IDs and any movement rows to insert after evaluation. |
| `manifest.json` | Seed, fixed clock, thresholds, units, counts and prerequisites. |

The default `--suite demo` evaluates 200 transfers. It includes the 22 focused
cases, seeded routine and near-limit transfers, additional alert combinations,
and a two-request sequence for one sender. Expected recommendations total 140
`ALLOW` and 60 `BLOCK`. The expected alert counts are 29 for rolling amount,
25 for rolling count, and 21 for single-transfer amount.

`--suite core` runs the 22 original independent cases. They cover below/equal/above
each threshold, all four combinations of multiple violations, empty history, the
window edges, duplicate deliveries, incoming transfers and other senders.

In the demo sequence, C and D each send 80,000 cents one minute apart. At C's
evaluation, A is exactly 24 hours old and the projected amount is 510,000 cents.
C receives `BLOCK`. After C's movement rows are inserted, D sees B and C as
history. A is outside the window and the projected amount is 490,000 cents.
D receives `ALLOW`.

The limits are strict `>` comparisons: rolling outgoing amount `500000`, rolling
distinct operation count `50`, single amount `100000`. Rolling totals include the
current submission once, with historical events in `[eventTime - 24h, eventTime)`.
Only submitted outgoing transfers count, including ones subsequently blocked or
unsuccessful. Identical delivery retries deduplicate by event identity, and the
count includes each distinct operation once. All fixtures use EUR cents.

Load `schema.sql` then **either** `seed.sql` **or** `history.jsonl` into an initially
empty dedicated test database selected by your ClickHouse client. For example,
using clickhouse-client in a shell that supports input redirection:

```sh
clickhouse-client --database v1_test --multiquery < target/synthetic-v1/schema.sql
clickhouse-client --database v1_test --multiquery < target/synthetic-v1/seed.sql
```

The client commands above use shell redirection; PowerShell users can invoke
them through WSL or pipe `Get-Content -Raw <file>` to their installed client.
The database must already exist. There are no database deletes or drops in the
generated SQL. Point the application at that same test database, then POST each
line of `requests.jsonl` as JSON in file order. Match responses to `expected.jsonl`
by request ID. Compare HTTP status, evaluation status, recommendation and alert
rule IDs. If the matching expectation has `seedAfterEvaluation`, insert those
rows into ClickHouse before sending the next request. The feature values can be
verified directly in ClickHouse. Keep expectations out of API requests.

The app implements all three rules as rule set `rules-v2`, with defaults matching
this suite. Configuration overrides must use `TRANSFER_OUT_AMOUNT_24H_LIMIT=500000`,
`TRANSFER_OUT_COUNT_24H_LIMIT=50`, and `TRANSFER_SINGLE_AMOUNT_LIMIT=100000`.
API persistence is currently a placeholder, which is why the seed is loaded
externally. A BLOCK is a policy expectation, not a confirmed-fraud annotation.

This case pack tests correctness rather than throughput or real fraud-detection
accuracy. Database outages and missing-feature fallback require separate live
fault-injection tests; they cannot be encoded as ordinary seed rows.

Run the generator's focused checks with:

```powershell
python -m unittest discover -s scripts -p "test_*.py"
```

To start the local stack and run the demo:

```powershell
docker compose up -d --build
python scripts/test_v1_docker_api.py
```

The runner inserts uniquely namespaced fixtures into the running ClickHouse
service and POSTs requests to localhost:8080. Seed rows remain in that database.
It checks the actual ClickHouse totals, then compares the API's HTTP status,
evaluation status, recommendation, matched alert rule IDs, and response IDs.
It inserts C only after evaluating C and checks D's totals after that insert.
A mismatch returns exit code 1. A setup or infrastructure failure returns 2.

Open `target/docker-v1-test/results.csv` in Excel for one row per transfer.
The CSV includes transaction details, measured and projected history totals,
actual alerts and recommendation, expected outcomes and mismatch detail.
`results.json` includes the summary counts and raw API responses, and `test.log`
records each check. The runner also keeps a fixture subdirectory for each run.
After a completed run, the reports at the output root reflect that run. Use
`--output` for a separate report directory, `--api-url` for another local
endpoint, or `--suite core` for the shorter run.
