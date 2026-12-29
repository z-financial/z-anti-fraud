#!/usr/bin/env python3
"""Warm up the local risk API, run a fixed request count, and save per-request CSV results."""

import argparse
import csv
import http.client
import json
import random
import statistics
import subprocess
import threading
import time
import urllib.parse
import uuid
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import generate_v1_test_data as fixtures
from seed_v1_performance_data import DEFAULT_OUTPUT, account_id, clickhouse, recipient_index, sender_index
from test_v1_docker_api import ALERT_CODES


CSV_FIELDS = (
    "request_number", "request_id", "event_id", "operation_id", "sender", "recipient", "amount_cents",
    "currency", "event_time_utc", "started_at_utc", "finished_at_utc", "latency_ms", "http_status",
    "evaluation_status", "recommendation", "alert_rules", "reason_codes", "rule_set_version",
    "policy_version", "error", "response_json",
)


def utc_now():
    return fixtures.iso_time(datetime.now(timezone.utc))


def requests_for_run(manifest, run_id, count):
    rng = random.Random(manifest["seed"] + 1)
    as_of = datetime.fromisoformat(manifest["asOf"].replace("Z", "+00:00"))
    for index in range(1, count + 1):
        sender = sender_index(rng, manifest["accountCount"], (20, 40, 40))
        recipient = recipient_index(rng, sender, manifest["accountCount"])
        amount = rng.randint(100_001, 150_000) if rng.random() < 0.1 else rng.randint(100, 75_000)
        transfer = fixtures.Transfer(
            f"{run_id}:event-{index:06d}", f"{run_id}:operation-{index:06d}",
            account_id(manifest["seed"], sender), account_id(manifest["seed"], recipient),
            amount, as_of,
        )
        yield fixtures.request(transfer)


class ApiClient:
    def __init__(self, url, timeout):
        parsed = urllib.parse.urlparse(url)
        self.host, self.port = parsed.hostname, parsed.port or 80
        self.path = parsed.path
        self.timeout = timeout
        self.local = threading.local()
        self.connections = []
        self.lock = threading.Lock()

    def send(self, item):
        index, payload = item
        event = payload["event"]
        body = json.dumps(payload, separators=(",", ":")).encode()
        if not hasattr(self.local, "connection"):
            connection = http.client.HTTPConnection(self.host, self.port, timeout=self.timeout)
            self.local.connection = connection
            with self.lock:
                self.connections.append(connection)
        connection = self.local.connection
        row = dict.fromkeys(CSV_FIELDS, "")
        row.update(request_number=index, request_id=payload["requestId"], event_id=event["eventId"],
                   operation_id=event["operationId"], sender=event["data"]["fromAccountId"],
                   recipient=event["data"]["toAccountId"], amount_cents=event["data"]["amount"],
                   currency=event["data"]["currency"], event_time_utc=event["eventTime"]["value"],
                   started_at_utc=utc_now())
        started = time.perf_counter()
        try:
            connection.request("POST", self.path, body, {"Content-Type": "application/json"})
            response = connection.getresponse()
            row["http_status"] = response.status
            raw = response.read()
            row["latency_ms"] = round((time.perf_counter() - started) * 1000, 3)
            row["finished_at_utc"] = utc_now()
            result = json.loads(raw)
            row.update(
                evaluation_status=result.get("status", ""),
                recommendation=result.get("recommendedAction") or "",
                alert_rules=" | ".join(sorted({reason["ruleId"] for reason in result.get("reasons", [])
                                               if reason.get("ruleId") and reason.get("code") in ALERT_CODES})),
                reason_codes=" | ".join(reason.get("code", "") for reason in result.get("reasons", [])),
                rule_set_version=result.get("ruleSetVersion") or "",
                policy_version=result.get("policyVersion") or "",
                response_json=json.dumps(result, separators=(",", ":")),
            )
            for key in ("requestId", "eventId", "operationId"):
                expected = payload["requestId"] if key == "requestId" else event[key]
                if result.get(key) != expected:
                    raise ValueError(f"Response {key} did not match the request")
        except (OSError, http.client.HTTPException, ValueError, AttributeError, TypeError) as error:
            connection.close()
            row["error"] = f"{type(error).__name__}: {error}"
        if row["latency_ms"] == "":
            row["latency_ms"] = round((time.perf_counter() - started) * 1000, 3)
            row["finished_at_utc"] = utc_now()
        return row

    def close(self):
        for connection in self.connections:
            connection.close()


def latency_summary(rows):
    values = sorted(row["latency_ms"] for row in rows)
    if not values:
        return None
    centiles = statistics.quantiles(values, n=100, method="inclusive") if len(values) > 1 else values * 99
    return {key: round(value, 3) for key, value in {
        "min": values[0], "mean": statistics.fmean(values), "p50": centiles[49],
        "p95": centiles[94], "p99": centiles[98], "max": values[-1],
    }.items()}


def wait_for_api(url):
    parsed = urllib.parse.urlparse(url)
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        connection = http.client.HTTPConnection(parsed.hostname, parsed.port or 80, timeout=5)
        try:
            connection.request("GET", "/actuator/health")
            response = connection.getresponse()
            response.read()
            if response.status == 200:
                return
        except (OSError, http.client.HTTPException):
            pass
        finally:
            connection.close()
        time.sleep(1)
    raise RuntimeError("The local API did not become ready within 60 seconds")


def run_phase(client, payloads, concurrency, writer=None):
    rows = []
    with ThreadPoolExecutor(max_workers=concurrency) as executor:
        for row in executor.map(client.send, enumerate(payloads, start=1)):
            rows.append(row)
            if writer:
                writer.writerow(row)
            if len(rows) % 1000 == 0:
                print(f"Completed {len(rows):,}/{len(payloads):,} measured requests.", flush=True)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_OUTPUT / "seed-manifest.json")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--api-url", default="http://127.0.0.1:8080/api/v1/risk-evaluations")
    parser.add_argument("--requests", type=int, default=10_000)
    parser.add_argument("--warmup", type=int, default=500)
    parser.add_argument("--concurrency", type=int, default=1)
    parser.add_argument("--timeout", type=float, default=15)
    args = parser.parse_args()
    parsed = urllib.parse.urlparse(args.api_url)
    if parsed.scheme != "http" or parsed.hostname not in ("127.0.0.1", "localhost", "::1"):
        parser.error("api-url must be a local HTTP endpoint")
    if parsed.path != "/api/v1/risk-evaluations" or parsed.query or parsed.fragment:
        parser.error("api-url must target /api/v1/risk-evaluations")
    if min(args.requests, args.concurrency, args.timeout) <= 0 or args.warmup < 0:
        parser.error("requests, concurrency and timeout must be positive, and warmup must be nonnegative")

    args.output.mkdir(parents=True, exist_ok=True)
    try:
        manifest = json.loads(args.manifest.read_text())
        if manifest.get("state") != "COMPLETE":
            raise RuntimeError("The seed manifest does not describe a completed, verified seed")
        actual_rows = int(clickhouse("SELECT count() FROM account_asset_movements FINAL;"))
        if actual_rows != manifest["verifiedRows"]:
            raise RuntimeError(f"Database has {actual_rows} rows. Seed manifest expects {manifest['verifiedRows']}")
        run_id = "perf-" + uuid.uuid4().hex[:12]
        payloads = list(requests_for_run(manifest, run_id, args.warmup + args.requests))
        wait_for_api(args.api_url)
        client = ApiClient(args.api_url, args.timeout)
        try:
            print(f"Database has {actual_rows:,} history rows. Event clock is {manifest['asOf']}.", flush=True)
            print(f"Warming up with {args.warmup:,} requests.", flush=True)
            warmup = run_phase(client, payloads[:args.warmup], args.concurrency)
            print(f"Starting {args.requests:,} measured requests at concurrency {args.concurrency}.", flush=True)
            with (args.output / "results.csv").open("w", encoding="utf-8-sig", newline="") as output:
                writer = csv.DictWriter(output, fieldnames=CSV_FIELDS)
                writer.writeheader()
                started_at = utc_now()
                started = time.perf_counter()
                rows = run_phase(client, payloads[args.warmup:], args.concurrency, writer)
                elapsed = time.perf_counter() - started
                finished_at = utc_now()
        finally:
            client.close()

        http_counts = Counter(str(row["http_status"] or "NO_RESPONSE") for row in rows)
        results = Counter(row["recommendation"] or row["evaluation_status"] or "NO_RESULT" for row in rows)
        errors = sum(bool(row["error"]) for row in rows)
        failures = sum(bool(row["error"]) or row["http_status"] != 200 for row in rows)
        start_ms = int(datetime.fromisoformat(started_at.replace("Z", "+00:00")).timestamp() * 1000)
        end_ms = int(datetime.fromisoformat(finished_at.replace("Z", "+00:00")).timestamp() * 1000)
        dashboard = ("http://localhost:3000/d/risk-api-performance/risk-api-performance"
                     f"?from={start_ms}&to={end_ms}")
        summary = {
            "runId": run_id, "apiUrl": args.api_url, "seedManifest": str(args.manifest.resolve()),
            "historyRows": actual_rows, "historySeed": manifest["seed"], "eventTime": manifest["asOf"],
            "warmupRequests": len(warmup),
            "warmupFailures": sum(bool(row["error"]) or row["http_status"] != 200 for row in warmup),
            "measuredRequests": len(rows), "concurrency": args.concurrency,
            "requestSenderWeights": {"busy": 20, "regular": 40, "sparse": 40},
            "startedAt": started_at, "finishedAt": finished_at,
            "elapsedSeconds": round(elapsed, 3), "requestsPerSecond": round(len(rows) / elapsed, 3),
            "httpStatusCounts": dict(http_counts), "apiResults": dict(results),
            "clientErrors": errors, "failedRequests": failures,
            "timeoutRequests": sum(row["error"].startswith("TimeoutError:") for row in rows),
            "clientLatencyMs": latency_summary(rows),
            "http200ClientLatencyMs": latency_summary([row for row in rows if row["http_status"] == 200]),
            "grafanaUrl": dashboard, "csvPath": str((args.output / "results.csv").resolve()),
            "historySemantics": "Fixed seeded submission history. Current API persistence is a placeholder.",
        }
        (args.output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        print(f"Finished {len(rows):,} measured requests in {elapsed:.1f}s. Failed requests: {failures}.")
        print(f"Throughput: {summary['requestsPerSecond']} requests/s. Client latency (ms): {summary['clientLatencyMs']}")
        print(f"API results: {dict(results)}")
        print(f"CSV: {summary['csvPath']}")
        print(f"Grafana: {dashboard}")
        return 1 if failures else 0
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.TimeoutExpired) as error:
        print(f"PERFORMANCE TEST ERROR: {error}", flush=True)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

