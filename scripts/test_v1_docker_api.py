#!/usr/bin/env python3
"""Seed namespaced fixtures and report how the local Docker API evaluates them."""

import argparse
import csv
import json
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

import generate_v1_test_data as generator


ROOT = Path(__file__).resolve().parents[1]
ALERT_CODES = {
    "TRANSFER_OUT_AMOUNT_24H_LIMIT_EXCEEDED",
    "TRANSFER_OUT_COUNT_24H_LIMIT_EXCEEDED",
    "TRANSFER_SINGLE_AMOUNT_LIMIT_EXCEEDED",
    "TRANSFER_OUT_AMOUNT_7D_LIMIT_EXCEEDED",
    "TRANSFER_OUT_COUNT_7D_LIMIT_EXCEEDED",
    "TRANSFER_OUT_TARGET_COUNT_24H_LIMIT_EXCEEDED",
    "TRANSFER_IN_SOURCE_COUNT_24H_LIMIT_EXCEEDED",
}


def docker(*args, input_text=None):
    result = subprocess.run(["docker", "compose", *args], cwd=ROOT, input=input_text,
                            text=True, encoding="utf-8", capture_output=True, timeout=60)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Docker command failed")
    return result.stdout.strip()


def history_query(payload):
    event = payload["event"]
    end = datetime.fromisoformat(event["eventTime"]["value"].replace("Z", "+00:00"))
    lower_day = generator.sql_value("event_time", generator.clickhouse_time(end - timedelta(hours=24)))
    lower_week = generator.sql_value("event_time", generator.clickhouse_time(end - timedelta(days=7)))
    upper = generator.sql_value("event_time", generator.clickhouse_time(end))
    account = generator.sql_value("account_id", event["data"]["fromAccountId"])
    target = generator.sql_value("counterparty_account_id", event["data"]["toAccountId"])
    source_event_id = generator.sql_value("source_event_id", event["eventId"])
    # Keep this check independent of the application's parameterized query.
    return (
        f"WITH event_time >= {lower_day} AS recent, "
        "event_type = 'money_movement.transfer.out' AS outgoing, "
        "event_type = 'money_movement.transfer.in' AS incoming "
        "SELECT sumIf(toInt128(amount), outgoing AND recent), "
        "uniqExactIf(operation_id, outgoing AND recent), "
        "sumIf(toInt128(amount), outgoing), uniqExactIf(operation_id, outgoing), "
        "uniqExactIf(counterparty_account_id, outgoing AND recent), "
        "uniqExactIf(counterparty_account_id, incoming AND recent), "
        f"countIf(outgoing AND recent AND counterparty_account_id = {target}) > 0, "
        "countIf(incoming AND recent AND counterparty_account_id = account_id) > 0 "
        f"FROM account_asset_movements FINAL WHERE account_id = {account} "
        "AND event_type IN ('money_movement.transfer.out', 'money_movement.transfer.in') "
        f"AND event_time >= {lower_week} AND event_time < {upper} "
        f"AND source_event_id != {source_event_id};"
    )


def evaluate_case(opener, api_url, payload, expected, totals):
    event = payload["event"]
    started = time.perf_counter()
    req = urllib.request.Request(api_url, json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    history = dict(zip(generator.HISTORY_KEYS, totals[:6], strict=True))
    amount, count, week_amount, week_count, targets, sources, target_seen, self_seen = totals
    self_transfer = event["data"]["fromAccountId"] == event["data"]["toAccountId"]
    projected = dict(zip(generator.PROJECTED_KEYS, (
        amount + event["data"]["amount"], count + 1,
        week_amount + event["data"]["amount"], week_count + 1,
        targets + int(not target_seen), sources + int(self_transfer and not self_seen),
    ), strict=True))
    history_checks = [(key, value, history[key]) for key, value in expected["expectedHistory"].items()]
    history_checks.extend((key, value, projected[key]) for key, value in expected["expectedProjected"].items())
    checks = history_checks.copy()
    body, actual = None, {}
    try:
        try:
            response = opener.open(req, timeout=15)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            actual["httpStatus"] = response.code
            body = json.loads(response.read())
        matched = sorted({reason["ruleId"] for reason in body.get("reasons", [])
                          if reason.get("ruleId") and reason.get("code") in ALERT_CODES})
        actual.update(status=body.get("status"), action=body.get("recommendedAction"),
                      matchedRuleIds=matched)
        checks.extend([
            ("HTTP status", expected["expectedHttpStatus"], actual["httpStatus"]),
            ("evaluation status", expected["expectedStatus"], actual["status"]),
            ("recommendation", expected["expectedAction"], actual["action"]),
            ("alert rules", sorted(expected["expectedMatchedRuleIds"]), matched),
            ("request ID", payload["requestId"], body.get("requestId")),
            ("event ID", event["eventId"], body.get("eventId")),
            ("operation ID", event["operationId"], body.get("operationId")),
        ])
    except (OSError, ValueError, AttributeError, TypeError) as error:
        actual["error"] = str(error)
    mismatches = [f"{label}: expected {want}, got {got}" for label, want, got in checks if want != got]
    if "error" in actual:
        mismatches.append(f"API error: {actual['error']}")
    return {
        "caseId": expected["caseId"],
        "passed": not mismatches,
        "historyPassed": all(want == got for _, want, got in history_checks),
        "elapsedMs": round((time.perf_counter() - started) * 1000, 1),
        "expected": expected,
        "actual": actual,
        "response": body,
        "transaction": {"requestId": payload["requestId"], "eventId": event["eventId"],
                        "operationId": event["operationId"], "eventTime": event["eventTime"]["value"],
                        **event["data"]},
        "actualHistory": history,
        "actualProjected": projected,
        "mismatches": mismatches,
    }


def alert_display(actual):
    if actual.get("matchedRuleIds"):
        return ", ".join(actual["matchedRuleIds"])
    return "No alert" if actual.get("status") == "COMPLETED" else ""


def evaluate_batch(client, opener, api_url, batch, log):
    totals = docker(*client, input_text="\n".join(history_query(payload) for payload, _ in batch)).splitlines()
    if len(totals) != len(batch):
        raise RuntimeError("Unexpected number of ClickHouse feature-query results")
    results = []
    for (payload, expected), total in zip(batch, totals, strict=True):
        totals = tuple(map(int, total.split("\t")))
        result = evaluate_case(opener, api_url, payload, expected, totals)
        results.append(result)
        actual = result["actual"]
        alerts = alert_display(actual) or "No result"
        verdict = "PASS" if result["passed"] else "FAIL"
        log(f"{verdict} {result['caseId']}: {actual.get('action') or 'No recommendation'} "
            f"[{alerts}] HTTP={actual.get('httpStatus', '-')} ({result['elapsedMs']} ms)")
        for mismatch in result["mismatches"]:
            log(f"  {mismatch}")
    return results


def write_results_csv(path, results):
    with path.open("w", encoding="utf-8-sig", newline="") as output:
        writer = csv.writer(output)
        writer.writerow([
            "Case ID", "Scenario", "Request ID", "Event ID", "Operation ID", "Sender", "Recipient",
            "Event time (UTC)", "Currency", "Amount (cents)", "Prior 24h outgoing amount (cents)",
            "Prior 24h outgoing operations", "24h amount including current (cents)",
            "24h operations including current", "Actual alerts", "Actual recommendation",
            "HTTP status", "Evaluation status", "Expected alerts", "Expected recommendation",
            "Test result", "Mismatch detail",
            "Prior 7d outgoing amount (cents)", "Prior 7d outgoing operations",
            "7d amount including current (cents)", "7d operations including current",
            "Prior 24h distinct target accounts", "24h distinct target accounts including current",
            "Prior 24h distinct source accounts", "24h distinct source accounts including current",
        ])
        for result in results:
            txn, history = result["transaction"], result["actualHistory"]
            projected = result["actualProjected"]
            expected, actual = result["expected"], result["actual"]
            writer.writerow([
                result["caseId"], expected["description"], txn["requestId"], txn["eventId"],
                txn["operationId"], txn["fromAccountId"], txn["toAccountId"], txn["eventTime"],
                txn["currency"], txn["amount"], history["transfer-out-amount-24h"], history["transfer-out-count-24h"],
                projected["amount24h"], projected["count24h"], alert_display(actual),
                actual.get("action"), actual.get("httpStatus"), actual.get("status"),
                ", ".join(expected["expectedMatchedRuleIds"]) or "No alert",
                expected["expectedAction"], "PASS" if result["passed"] else "FAIL",
                " | ".join(result["mismatches"]),
                history["transfer-out-amount-7d"], history["transfer-out-count-7d"],
                projected["amount7d"], projected["count7d"],
                history["transfer-out-target-count-24h"], projected["targetCount24h"],
                history["transfer-in-source-count-24h"], projected["sourceCount24h"],
            ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api-url", default="http://127.0.0.1:8080/api/v1/risk-evaluations")
    parser.add_argument("--output", type=Path, default=ROOT / "target/docker-v1-test")
    parser.add_argument("--suite", choices=("demo", "core"), default="demo")
    parser.add_argument("--seed", type=int, default=generator.DEFAULT_SEED)
    parser.add_argument("--as-of", default=generator.DEFAULT_AS_OF,
                        help="Fixed evaluation timestamp with explicit UTC offset")
    args = parser.parse_args()
    parsed = urllib.parse.urlparse(args.api_url)
    if parsed.hostname not in ("localhost", "127.0.0.1", "::1") or parsed.scheme != "http":
        parser.error("api-url must be a local HTTP endpoint")
    args.output.mkdir(parents=True, exist_ok=True)
    log_path = args.output / "test.log"
    log_path.write_text("", encoding="utf-8")

    def log(line):
        print(line, flush=True)
        with log_path.open("a", encoding="utf-8") as output:
            output.write(line + "\n")

    try:
        run_id = "docker-v1-" + uuid.uuid4().hex[:12]
        fixture_dir = args.output / run_id
        clock = datetime.fromisoformat(args.as_of.replace("Z", "+00:00"))
        manifest = generator.generate(fixture_dir, run_id, clock, suite=args.suite, seed=args.seed)
        log(f"Endpoint: {args.api_url}")
        log(f"Fixture namespace: {run_id}; suite: {args.suite}; seed: {args.seed}")
        env_names = ("TRANSFER_OUT_AMOUNT_24H_LIMIT", "TRANSFER_OUT_COUNT_24H_LIMIT",
                     "TRANSFER_SINGLE_AMOUNT_LIMIT", "TRANSFER_OUT_AMOUNT_7D_LIMIT",
                     "TRANSFER_OUT_COUNT_7D_LIMIT", "TRANSFER_OUT_TARGET_COUNT_24H_LIMIT",
                     "TRANSFER_IN_SOURCE_COUNT_24H_LIMIT")
        limits = dict(zip(env_names, docker("exec", "-T", "app", "printenv", *env_names).splitlines()))
        for name, limit in limits.items():
            log(f"Deployed {name}={limit}")
        if list(limits.values()) != list(map(str, generator.LIMITS.values())):
            raise RuntimeError("Deployed rule limits differ from fixture limits")
        client = ['exec', '-T', 'clickhouse', 'sh', '-c',
                  'exec clickhouse-client --user "$CLICKHOUSE_USER" '
                  '--password "$CLICKHOUSE_PASSWORD" --database "$CLICKHOUSE_DB" --multiquery']
        sql = (fixture_dir / "schema.sql").read_text(encoding="utf-8") + "\n"
        sql += (fixture_dir / "seed.sql").read_text(encoding="utf-8")
        docker(*client, input_text=sql)
        log(f"Seeded {manifest['historyRowCount']} initial movement rows, including retry fixtures.")
        requests = [json.loads(line) for line in (fixture_dir / "requests.jsonl").read_text().splitlines()]
        expected = {entry["requestId"]: entry for entry in
                    map(json.loads, (fixture_dir / "expected.jsonl").read_text().splitlines())}
        # Do not send loopback test requests through a configured external HTTP proxy.
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        results, batch = [], []
        for payload in requests:
            want = expected[payload["requestId"]]
            batch.append((payload, want))
            if staged_rows := want.get("seedAfterEvaluation"):
                results.extend(evaluate_batch(client, opener, args.api_url, batch, log))
                docker(*client, input_text=generator.insert_movements_sql(staged_rows))
                log(f"Seeded submitted transfer after evaluating {want['caseId']}.")
                batch.clear()
        if batch:
            results.extend(evaluate_batch(client, opener, args.api_url, batch, log))
        passed = sum(r["passed"] for r in results)
        actions = Counter(r["actual"].get("action") or "No recommendation" for r in results)
        alerts = Counter(rule for r in results for rule in r["actual"].get("matchedRuleIds", []))
        summary = {"apiUrl": args.api_url, "runId": run_id,
                   "suite": args.suite, "seed": args.seed, "asOf": manifest["asOf"],
                   "deployedLimits": limits, "historyChecksPassed": sum(r["historyPassed"] for r in results),
                   "expectedActions": manifest["expectedActions"], "actualActions": dict(actions),
                   "expectedAlertsByRule": manifest["expectedAlertsByRule"],
                   "actualAlertsByRule": {rule: alerts[rule] for rule in generator.LIMITS},
                   "passed": passed, "failed": len(results) - passed, "total": len(results),
                   "results": results}
        (args.output / "results.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        write_results_csv(args.output / "results.csv", results)
        log(f"RESULT: {passed}/{len(results)} passed; {len(results) - passed} failed.")
        log(f"Recommendations: {dict(actions)}")
        log(f"Alerts by rule: {summary['actualAlertsByRule']}")
        log(f"Saved CSV report: {(args.output / 'results.csv').resolve()}")
        return 0 if passed == len(results) else 1
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as error:
        log(f"TEST ERROR: {error}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
