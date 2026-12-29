#!/usr/bin/env python3
"""Truncate the local Compose history table and seed paired ordinary transfers in batches."""

import argparse
import json
import random
import subprocess
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import generate_v1_test_data as fixtures
from test_v1_docker_api import ROOT, docker


DEFAULT_OUTPUT = ROOT / "target/performance-v1"
CLICKHOUSE_CLIENT = (
    "exec", "-T", "clickhouse", "sh", "-c",
    'exec clickhouse-client --user "$CLICKHOUSE_USER" '
    '--password "$CLICKHOUSE_PASSWORD" --database "$CLICKHOUSE_DB" --multiquery',
)


def clickhouse(sql):
    return docker(*CLICKHOUSE_CLIENT, input_text=sql)


def account_id(seed, index):
    return f"perf-{seed}:account-{index:05d}"


def sender_index(rng, accounts, weights):
    dense_end = accounts // 10
    regular_end = accounts * 4 // 10
    cohort = rng.choices(("busy", "regular", "sparse"), weights=weights)[0]
    lower, upper = {"busy": (0, dense_end), "regular": (dense_end, regular_end),
                    "sparse": (regular_end, accounts)}[cohort]
    return rng.randrange(lower, upper)


def recipient_index(rng, sender, accounts):
    # Repeated recipients and new recipients exercise both distinct-account paths.
    if rng.random() < 0.8:
        return (sender + rng.randint(1, 8)) % accounts
    return (sender + rng.randint(1, accounts - 1)) % accounts


def history_transfers(rows, accounts, seed, as_of):
    rng = random.Random(seed)
    for index in range(rows // 2):
        sender = sender_index(rng, accounts, (70, 25, 5))
        recipient = recipient_index(rng, sender, accounts)
        event_time = as_of - timedelta(milliseconds=rng.randint(1, 8 * 24 * 60 * 60 * 1000))
        amount = rng.randint(100, 20_000)
        yield fixtures.Transfer(
            f"perf-{seed}:history-{index:07d}", f"perf-{seed}:operation-{index:07d}",
            account_id(seed, sender), account_id(seed, recipient), amount, event_time,
        )


def storage_stats():
    values = list(map(int, clickhouse(
        "SELECT coalesce(sum(rows), 0), coalesce(sum(data_compressed_bytes), 0), "
        "coalesce(sum(data_uncompressed_bytes), 0), coalesce(sum(bytes_on_disk), 0) "
        "FROM system.parts WHERE active AND database = currentDatabase() "
        "AND table = 'account_asset_movements';"
    ).split("\t")))
    return dict(zip(("rowsInActiveParts", "compressedBytes", "uncompressedBytes", "bytesOnDisk"), values,
                    strict=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=1_000_000, help="Number of movement rows, including OUT and IN")
    parser.add_argument("--accounts", type=int, default=10_000)
    parser.add_argument("--batch-rows", type=int, default=20_000)
    parser.add_argument("--seed", type=int, default=20261126)
    parser.add_argument("--as-of", help="UTC evaluation time. Defaults to the current UTC time.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    if args.rows < 2 or args.rows % 2 or args.batch_rows < 2 or args.batch_rows % 2:
        parser.error("rows and batch-rows must be positive even integers")
    if args.accounts < 10:
        parser.error("accounts must be at least 10")

    args.output.mkdir(parents=True, exist_ok=True)
    manifest_path = args.output / "seed-manifest.json"
    manifest = {"state": "STARTING", "rowsRequested": args.rows}
    try:
        as_of = (datetime.fromisoformat(args.as_of.replace("Z", "+00:00")) if args.as_of
                 else datetime.now(timezone.utc).replace(microsecond=0))
        if as_of.tzinfo is None or as_of.microsecond % 1000:
            raise ValueError("as-of must include an offset and have at most millisecond precision")
        as_of = as_of.astimezone(timezone.utc)
        manifest.update(
            state="SEEDING", seed=args.seed, asOf=fixtures.iso_time(as_of),
            accountCount=args.accounts, transferCount=args.rows // 2,
            batchRows=args.batch_rows, insertedRows=0, currency="EUR", amountUnit="cents",
            historyWindowDays=8, senderHistoryWeights={"busy": 70, "regular": 25, "sparse": 5},
            table="account_asset_movements",
            startedAt=fixtures.iso_time(datetime.now(timezone.utc)),
        )
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        # Fail a missing-container check before changing any data.
        docker("exec", "-T", "clickhouse", "true")
        schema = (ROOT / "src/main/resources/db/clickhouse/account_asset_movements.sql").read_text()
        clickhouse(schema)
        clickhouse("TRUNCATE TABLE account_asset_movements SYNC;")
        print(f"Truncated the local account_asset_movements table. Seeding {args.rows:,} rows.", flush=True)
        started = time.perf_counter()
        batch = []
        for transfer in history_transfers(args.rows, args.accounts, args.seed, as_of):
            batch.extend(fixtures.movement_rows(transfer))
            if len(batch) == args.batch_rows:
                insert_batch(batch)
                manifest["insertedRows"] += len(batch)
                batch.clear()
                if manifest["insertedRows"] % 100_000 == 0:
                    print(f"Seeded {manifest['insertedRows']:,}/{args.rows:,} rows.", flush=True)
        if batch:
            insert_batch(batch)
            manifest["insertedRows"] += len(batch)

        actual = tuple(map(int, clickhouse(
            "SELECT count(), countIf(event_type = 'money_movement.transfer.out'), "
            "countIf(event_type = 'money_movement.transfer.in'), uniqExact(source_event_id), "
            "countIf(isNull(counterparty_account_id)) FROM account_asset_movements FINAL;"
        ).split("\t")))
        expected = (args.rows, args.rows // 2, args.rows // 2, args.rows // 2, 0)
        if actual != expected:
            raise RuntimeError(f"Seed verification failed. Expected {expected}, got {actual}.")
        manifest.update(state="COMPLETE", verifiedRows=actual[0], storage=storage_stats(),
                        elapsedSeconds=round(time.perf_counter() - started, 3),
                        finishedAt=fixtures.iso_time(datetime.now(timezone.utc)))
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(f"Verified {actual[0]:,} rows, {actual[3]:,} transfers, and all counterparties.", flush=True)
        print(f"ClickHouse storage: {manifest['storage']['bytesOnDisk'] / 1_000_000:.1f} MB on disk.", flush=True)
        print(f"Saved {manifest_path.resolve()}", flush=True)
        return 0
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as error:
        manifest.update(state="FAILED", error=str(error))
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(f"SEED ERROR: {error}", flush=True)
        return 2


def insert_batch(rows):
    encoded = "\n".join(json.dumps(row, separators=(",", ":")) for row in rows)
    clickhouse("INSERT INTO account_asset_movements FORMAT JSONEachRow\n" + encoded + "\n")


if __name__ == "__main__":
    raise SystemExit(main())

