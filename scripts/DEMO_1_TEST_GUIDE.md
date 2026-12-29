# Run the Demo 1 transfer test

The [test runner](test_v1_docker_api.py) generates 200 synthetic transfer
requests, loads their history into local ClickHouse, and sends the requests to
the Java risk API. It checks which rules alert and whether the API recommends
`ALLOW` or `BLOCK`.

## Start the stack and run the test

Open PowerShell in the repository root. Start Docker Desktop and make sure
Python 3.10 or newer is available. The scripts use the Python standard library.

```powershell
docker compose up -d --build
docker compose ps
python scripts/test_v1_docker_api.py
```

If the stack is already running, start with the Python command. The test targets
`http://127.0.0.1:8080/api/v1/risk-evaluations` by default. It expects the
`rules-v3` limits of 500,000 cents and 50 operations over 24 hours, 100,000 cents
for a single transfer, 2,000,000 cents and 200 operations over seven days, and
20 distinct targets and 20 distinct sources over 24 hours. Each rule alerts
only when its value exceeds the limit. All account features describe the
current sender, including accounts that previously paid that sender.

With the default configuration, a successful run reports **200/200 passed**,
**132 `ALLOW`**, and **68 `BLOCK`**. A single transfer can trigger several rules.

## Open and read the results

Open `target/docker-v1-test/results.csv` in Excel. Each row shows the current
transfer, the rule inputs, the actual alerts and recommendation, and the test
verdict.

| CSV column | Where the value comes from |
| --- | --- |
| Transaction details | The synthetic request sent to the API. |
| Prior 24h outgoing amount | ClickHouse sums eligible outgoing transfers from the seeded history. |
| Prior 24h outgoing operations | ClickHouse counts distinct operation IDs in that history. |
| 24h amount including current | The runner adds the current transfer amount to the verified prior amount. |
| 24h operations including current | The runner adds one to the verified prior operation count. |
| Prior 7d outgoing amount and operations | ClickHouse aggregates the sender's seven-day outgoing history. |
| 7d totals including current | The runner adds the current amount and one operation. |
| Prior distinct target and source accounts | ClickHouse counts recipients paid by the sender and sources that paid the sender within 24 hours. |
| Distinct accounts including current | The current recipient is included once. A self-transfer also includes its incoming source once. |
| Actual alerts and recommendation | The Java API response. A completed evaluation with no matching rules shows `No alert`. |
| Expected alerts and recommendation | The fixture for that case. |
| Test result and mismatch detail | The runner compares ClickHouse totals, HTTP and evaluation statuses, the alert set, the recommendation, and response IDs with the expected values. |

`results.json` contains the summary and raw API responses. `test.log` records
the setup and per-case checks. The exit code is `0` if every case passes, `1`
if a case fails, and `2` if setup or infrastructure fails. Each run keeps its
fixtures in a subdirectory under the output folder. Use `--output` to save
another run's report separately.

## How the history works

The runner seeds individual historical transfers before calling the API. It
gives each independent case its own sender and earlier history. Most current
transfers share a fixed UTC event time for repeatability. ClickHouse calculates
history separately for each sender using the current transfer's own window
`[eventTime − 24 hours, eventTime)`. History at the start of the window counts.
History at the current event time is excluded.

Filter the CSV by `rolling-window-c` and `rolling-window-d` to see two requests
for the same sender. Both send 80,000 cents, one minute apart.

| Current transfer | UTC event time | History counted | 24h total including current | API recommendation |
| --- | --- | --- | ---: | --- |
| C | Nov 10, 12:00 | A + B | 510,000 cents | `BLOCK` with a rolling amount alert |
| D | Nov 10, 12:01 | B + C | 490,000 cents | `ALLOW` with no alert |

A was seeded at Nov 9, 12:00 UTC, exactly 24 hours before C. By D's evaluation,
A has aged out. The runner inserts C after evaluating it because V1 uses
submitted transfers as history, including blocked submissions. Each run uses
unique synthetic account IDs so it can run against the same local database
again. The seeded rows stay in that database.

## Common options

```powershell
# Run the 46 focused boundary and rule-combination cases
python scripts/test_v1_docker_api.py --suite core

# Generate a different demo batch and save its report separately
python scripts/test_v1_docker_api.py --seed 42 --output target/docker-v1-seed-42

# Generate fixture files offline for inspection
python scripts/generate_v1_test_data.py
```

The offline generator writes to `target/synthetic-v1`. See the
[fixtures guide](V1_FIXTURES.md) for the file formats and manual loading instructions.
