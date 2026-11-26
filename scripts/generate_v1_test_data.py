#!/usr/bin/env python3
"""Generate deterministic, offline V1 transfer fixtures. Requires Python 3.10+."""

import argparse
import base64
import json
import random
import re
from collections import Counter
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone
from pathlib import Path


AMOUNT_RULE = "transfer-out-amount-24h-limit"
COUNT_RULE = "transfer-out-count-24h-limit"
SINGLE_RULE = "transfer-single-amount-limit"
AMOUNT_7D_RULE = "transfer-out-amount-7d-limit"
COUNT_7D_RULE = "transfer-out-count-7d-limit"
TARGET_RULE = "transfer-out-target-count-24h-limit"
SOURCE_RULE = "transfer-in-source-count-24h-limit"
SOURCE = "urn:service:transfers"
LIMITS = {AMOUNT_RULE: 500_000, COUNT_RULE: 50, SINGLE_RULE: 100_000,
          AMOUNT_7D_RULE: 2_000_000, COUNT_7D_RULE: 200, TARGET_RULE: 20, SOURCE_RULE: 20}
HISTORY_KEYS = ("transfer-out-amount-24h", "transfer-out-count-24h",
                "transfer-out-amount-7d", "transfer-out-count-7d",
                "transfer-out-target-count-24h", "transfer-in-source-count-24h")
PROJECTED_KEYS = ("amount24h", "count24h", "amount7d", "count7d", "targetCount24h", "sourceCount24h")
DEFAULT_SEED = 20261110
DEFAULT_AS_OF = "2026-11-10T12:00:00.000Z"
FILES = ("history.jsonl", "requests.jsonl", "expected.jsonl", "manifest.json",
         "schema.sql", "seed.sql")


@dataclass(frozen=True)
class Transfer:
    event_id: str
    operation_id: str
    sender: str
    recipient: str
    amount: int
    time: datetime


@dataclass
class Scenario:
    case_id: str
    description: str
    current: Transfer
    expected_amount: int
    expected_count: int
    matched_rules: tuple[str, ...]
    history: list[Transfer] = field(default_factory=list)
    submit_to_history_after_evaluation: bool = False


def iso_time(value: datetime) -> str:
    return value.isoformat(timespec="milliseconds").replace("+00:00", "Z")


def make_scenario(run_id, as_of, name, description, amounts, current, rules=(), *, minutes=None):
    prefix = f"{run_id}:{name}"
    sender = f"{prefix}:sender"
    candidate = Transfer(f"{prefix}:current", f"{prefix}:current-op",
                         sender, f"{prefix}:recipient", current, as_of)
    if minutes is None:
        minutes = range(1, len(amounts) + 1)
    history = [Transfer(f"{prefix}:history-{i:03d}", f"{prefix}:operation-{i:03d}",
                        sender, f"{prefix}:recipient-{i % 10:03d}", amount,
                        as_of - timedelta(minutes=offset))
               for i, (amount, offset) in enumerate(zip(amounts, minutes, strict=True))]
    return Scenario(name, description, candidate, sum(amounts), len(amounts), tuple(rules), history)


def build_scenarios(run_id: str, as_of: datetime) -> list[Scenario]:
    scenarios = []

    def case(name, description, amounts, current, rules=()):
        scenario = make_scenario(run_id, as_of, name, description, amounts, current, rules)
        scenarios.append(scenario)
        return scenario

    case("empty-history", "New sender; current submission counts once.", [], 1)
    for suffix, current, rules in (
        ("below", 49_999, ()), ("equal", 50_000, ()),
        ("above", 50_001, (AMOUNT_RULE,)),
    ):
        case(f"amount-{suffix}", "Only the 24-hour amount boundary varies.",
             [90_000] * 5, current, rules)
    for suffix, count, rules in (
        ("below", 48, ()), ("equal", 49, ()),
        ("above", 50, (COUNT_RULE,)),
    ):
        case(f"count-{suffix}", "Only the projected distinct-operation count varies.",
             [1_000] * count, 1_000, rules)
    for suffix, amount, rules in (
        ("below", 99_999, ()), ("equal", 100_000, ()),
        ("above", 100_001, (SINGLE_RULE,)),
    ):
        case(f"single-{suffix}", "Only the single-transfer amount boundary varies.",
             [], amount, rules)

    case("amount-and-count", "Both rolling limits exceed their thresholds.",
         [10_000] * 50, 1, (AMOUNT_RULE, COUNT_RULE))
    case("amount-and-single", "Rolling amount and single-transfer limits match.",
         [90_000] * 5, 100_001, (AMOUNT_RULE, SINGLE_RULE))
    case("count-and-single", "Count and single-transfer limits match.",
         [1_000] * 50, 100_001, (COUNT_RULE, SINGLE_RULE))
    case("all-three", "All three rule IDs must be reported.",
         [9_000] * 50, 100_001, (AMOUNT_RULE, COUNT_RULE, SINGLE_RULE))

    boundary = case("cutoff-included", "History exactly 24 hours old is included.",
                    [90_000] * 5, 1, (AMOUNT_RULE,))
    extra = Transfer(f"{run_id}:cutoff-included:edge", f"{run_id}:cutoff-included:edge-op",
                     boundary.current.sender, boundary.current.recipient, 50_000,
                     as_of - timedelta(hours=24))
    boundary.history.append(extra)
    boundary.expected_amount += extra.amount
    boundary.expected_count += 1

    for name, offset in (
        ("cutoff-excluded", -timedelta(hours=24, milliseconds=1)),
        ("same-time-excluded", timedelta(0)),
        ("future-excluded", timedelta(milliseconds=1)),
    ):
        scenario = case(name, "Out-of-window history must not affect the decision.",
                        [90_000] * 5, 50_000)
        scenario.history.append(Transfer(
            f"{run_id}:{name}:noise", f"{run_id}:{name}:noise-op",
            scenario.current.sender, scenario.current.recipient, 1, as_of + offset))

    for name, amounts, current in (
        ("duplicate-amount", [90_000] * 5, 50_000),
        ("duplicate-count", [1_000] * 49, 1_000),
    ):
        scenario = case(name, "Identical redelivery must not inflate history.", amounts, current)
        scenario.history.append(scenario.history[-1])

    incoming = case("incoming-excluded", "Incoming transfers are not outgoing history.",
                    [90_000] * 5, 50_000)
    incoming.history.append(Transfer(
        f"{run_id}:incoming:noise", f"{run_id}:incoming:noise-op",
        f"{run_id}:incoming:external", incoming.current.sender,
        1, as_of - timedelta(seconds=1)))
    other = case("other-account-excluded", "Other senders do not affect this sender.",
                 [90_000] * 5, 50_000)
    other.history.append(Transfer(
        f"{run_id}:other:noise", f"{run_id}:other:noise-op", f"{run_id}:other:sender",
        other.current.recipient, 1, as_of - timedelta(seconds=1)))
    scenarios.extend(build_new_rule_scenarios(run_id, as_of))
    return scenarios


def build_new_rule_scenarios(run_id: str, as_of: datetime) -> list[Scenario]:
    scenarios = []

    def add(name, amounts=(), current=1, rules=(), *, age_minutes=1, distinct_targets=False,
            incoming_sources=0):
        scenario = make_scenario(run_id, as_of, name, name.replace("-", " "), amounts, current, rules,
                                 minutes=[age_minutes] * len(amounts))
        if distinct_targets:
            scenario.history = [replace(item, recipient=f"{run_id}:{name}:target-{i}")
                                for i, item in enumerate(scenario.history)]
        for i in range(incoming_sources):
            prefix = f"{run_id}:{name}:incoming-{i}"
            scenario.history.append(Transfer(prefix, prefix, f"{prefix}:sender",
                                             scenario.current.sender, 1, as_of - timedelta(minutes=1)))
        # The declared alert set is independent of feature computation.
        scenario.expected_amount, scenario.expected_count = history_totals(scenario)
        scenarios.append(scenario)
        return scenario

    for suffix, delta in (("below", -1), ("equal", 0), ("above", 1)):
        add(f"amount-7d-{suffix}", [390_000] * 5, 50_000 + delta,
            (AMOUNT_7D_RULE,) if delta > 0 else (), age_minutes=2 * 24 * 60)
        add(f"count-7d-{suffix}", [1] * (199 + delta), 1,
            (COUNT_7D_RULE,) if delta > 0 else (), age_minutes=2 * 24 * 60)
        add(f"target-count-{suffix}", [1] * (19 + delta), 1,
            (TARGET_RULE,) if delta > 0 else (), distinct_targets=True)
        add(f"source-count-{suffix}", rules=(SOURCE_RULE,) if delta > 0 else (),
            incoming_sources=20 + delta)

    repeated = add("existing-target-at-limit", [1] * 20, distinct_targets=True)
    repeated.current = replace(repeated.current, recipient=repeated.history[0].recipient)
    repeated = add("repeated-target-payments", [1] * 49)
    repeated.history = [replace(item, recipient=repeated.current.recipient) for item in repeated.history]
    repeated = add("repeated-source-payments", incoming_sources=40)
    repeated.history = [replace(item, sender=f"{run_id}:repeated-source") for item in repeated.history]

    for suffix, delta in (("included", 0), ("excluded", -1)):
        scenario = add(f"seven-day-cutoff-{suffix}", [390_000] * 5, 50_000,
                       (AMOUNT_7D_RULE,) if delta == 0 else (), age_minutes=2 * 24 * 60)
        prefix = f"{run_id}:{scenario.case_id}:edge"
        scenario.history.append(Transfer(prefix, prefix, scenario.current.sender, scenario.current.recipient,
                                         1, as_of - timedelta(days=7) + timedelta(milliseconds=delta)))
        scenario = add(f"target-cutoff-{suffix}", [1] * 20,
                       rules=(TARGET_RULE,) if delta == 0 else (), distinct_targets=True)
        scenario.history[0] = replace(scenario.history[0],
                                     time=as_of - timedelta(hours=24) + timedelta(milliseconds=delta))
        scenario.expected_amount, scenario.expected_count = history_totals(scenario)
        scenario = add(f"source-cutoff-{suffix}", rules=(SOURCE_RULE,) if delta == 0 else (),
                       incoming_sources=21)
        scenario.history[0] = replace(scenario.history[0],
                                     time=as_of - timedelta(hours=24) + timedelta(milliseconds=delta))

    for existing in (False, True):
        scenario = add("self-transfer-existing" if existing else "self-transfer-new")
        scenario.current = replace(scenario.current, recipient=scenario.current.sender)
        if existing:
            item = replace(scenario.current, event_id=scenario.case_id + "-history",
                           operation_id=scenario.case_id + "-history", time=as_of - timedelta(minutes=1))
            scenario.history.append(item)
            scenario.expected_amount, scenario.expected_count = history_totals(scenario)

    scenario = add("all-seven-rules", [9_000] * 50, 100_001, tuple(LIMITS),
                   distinct_targets=True, incoming_sources=21)
    for i in range(150):
        prefix = f"{run_id}:all-seven-rules:older-{i}"
        scenario.history.append(Transfer(prefix, prefix, scenario.current.sender, scenario.current.recipient,
                                         11_000, as_of - timedelta(days=2)))
    return scenarios


def build_demo_scenarios(run_id: str, as_of: datetime, seed: int) -> list[Scenario]:
    scenarios = build_scenarios(run_id, as_of)
    rng = random.Random(seed)

    def add(name, index, description, current, projected_amount, projected_count, rules=()):
        count = projected_count - 1
        total = projected_amount - current
        amounts = []
        if count:
            cuts = sorted(rng.sample(range(1, total), count - 1))
            endpoints = [0, *cuts, total]
            amounts = [right - left for left, right in zip(endpoints, endpoints[1:])]
        minutes = rng.sample(range(1, 24 * 60), count)
        scenarios.append(make_scenario(run_id, as_of, f"{name}-{index:03d}", description,
                                       amounts, current, rules, minutes=minutes))

    for name, quota, low, high in (("new-sender", 1, 0, 0),
                                   ("occasional-sender", 55, 1, 8),
                                   ("active-sender", 20, 9, 40)):
        for index in range(1, quota + 1):
            count = rng.randint(low, high)
            band = rng.choices([(100, 5_000), (5_001, 25_000), (25_001, 75_000)],
                               weights=[70, 25, 5])[0]
            current = rng.randint(*band)
            history = rng.randint(count * 100, min(count * 25_000, 400_000 - current))
            add(name, index, "Routine transfer with varied outgoing history.",
                current, current + history, count + 1)

    # D and C occupy one near-amount ALLOW and one amount-only BLOCK slot below.
    for name, quota in (("near-amount", 7), ("near-count", 9), ("near-single", 9)):
        for index in range(1, quota + 1):
            current = rng.randint(95_000, 99_998) if name == "near-single" else rng.randint(1_000, 75_000)
            projected_amount = (rng.randint(475_000, 499_998) if name == "near-amount"
                                else current + rng.randint(5_000, 200_000))
            projected_count = rng.randint(47, 49) if name == "near-count" else rng.randint(2, 30)
            add(name, index, "Close to one rule threshold with no alert.",
                current, projected_amount, projected_count)

    for name, quota, rules in (
        ("amount-only", 17, (AMOUNT_RULE,)),
        ("count-only", 15, (COUNT_RULE,)),
        ("single-only", 11, (SINGLE_RULE,)),
        ("amount-count", 2, (AMOUNT_RULE, COUNT_RULE)),
        ("amount-single", 2, (AMOUNT_RULE, SINGLE_RULE)),
        ("count-single", 2, (COUNT_RULE, SINGLE_RULE)),
        ("three-alerts", 2, (AMOUNT_RULE, COUNT_RULE, SINGLE_RULE)),
    ):
        for index in range(1, quota + 1):
            current = (rng.randint(100_002, 155_000) if SINGLE_RULE in rules
                       else rng.randint(1_000, 90_000))
            projected_amount = (rng.randint(500_002, 700_000) if AMOUNT_RULE in rules
                                else current + rng.randint(5_000, 220_000))
            projected_count = rng.randint(52, 65) if COUNT_RULE in rules else rng.randint(2, 40)
            add(name, index, "Seeded variation of a specific alert combination.",
                current, projected_amount, projected_count, rules)

    prefix = f"{run_id}:rolling-window"

    def same_sender(name, amount, time):
        return Transfer(f"{prefix}:{name}", f"{prefix}:{name}-op", f"{prefix}:sender",
                        f"{prefix}:recipient", amount, time)

    a = same_sender("a", 100_000, as_of - timedelta(hours=24))
    b = same_sender("b", 330_000, as_of - timedelta(hours=23))
    c = same_sender("c", 80_000, as_of)
    d = same_sender("d", 80_000, as_of + timedelta(minutes=1))
    scenarios.extend([
        Scenario("rolling-window-c", "A is exactly 24 hours old and its amount counts.",
                 c, 430_000, 2, (AMOUNT_RULE,), [a, b], submit_to_history_after_evaluation=True),
        Scenario("rolling-window-d", "A has aged out. The blocked submission C still counts.",
                 d, 410_000, 2, ()),
    ])
    return scenarios


def history_totals(scenario: Scenario, history=None) -> tuple[int, int]:
    """Independent check against declared scenario totals; identical deliveries deduplicate."""
    unique = {item.event_id: item for item in (scenario.history if history is None else history)}
    eligible = [transfer for transfer in unique.values()
                if transfer.sender == scenario.current.sender
                and scenario.current.time - timedelta(hours=24) <= transfer.time < scenario.current.time
                and transfer.event_id != scenario.current.event_id]
    return sum(transfer.amount for transfer in eligible), len({t.operation_id for t in eligible})


def scenario_features(scenario: Scenario, history) -> tuple[dict, dict]:
    current = scenario.current
    unique = {item.event_id: item for item in history}
    eligible = [item for item in unique.values()
                if item.event_id != current.event_id
                and current.time - timedelta(days=7) <= item.time < current.time]
    outgoing = [item for item in eligible if item.sender == current.sender]
    outgoing_day = [item for item in outgoing if item.time >= current.time - timedelta(hours=24)]
    incoming_day = [item for item in eligible if item.recipient == current.sender
                    and item.time >= current.time - timedelta(hours=24)]
    targets = {item.recipient for item in outgoing_day}
    sources = {item.sender for item in incoming_day}
    values = dict(zip(HISTORY_KEYS, (
        sum(item.amount for item in outgoing_day), len({item.operation_id for item in outgoing_day}),
        sum(item.amount for item in outgoing), len({item.operation_id for item in outgoing}),
        len(targets), len(sources),
    ), strict=True))
    projected = dict(zip(PROJECTED_KEYS, (
        values[HISTORY_KEYS[0]] + current.amount, values[HISTORY_KEYS[1]] + 1,
        values[HISTORY_KEYS[2]] + current.amount, values[HISTORY_KEYS[3]] + 1,
        len(targets | {current.recipient}),
        len(sources | ({current.sender} if current.sender == current.recipient else set())),
    ), strict=True))
    return values, projected


def validate(scenarios: list[Scenario]) -> None:
    history = [item for scenario in scenarios for item in scenario.history]
    for scenario in scenarios:
        amount, count = history_totals(scenario, history)
        if (amount, count) != (scenario.expected_amount, scenario.expected_count):
            raise ValueError(f"Incorrect history expectations: {scenario.case_id}")
        _, projected = scenario_features(scenario, history)
        matched = tuple(rule for rule, value in (
            (AMOUNT_RULE, amount + scenario.current.amount),
            (COUNT_RULE, count + 1), (SINGLE_RULE, scenario.current.amount),
            (AMOUNT_7D_RULE, projected["amount7d"]), (COUNT_7D_RULE, projected["count7d"]),
            (TARGET_RULE, projected["targetCount24h"]), (SOURCE_RULE, projected["sourceCount24h"]),
        ) if value > LIMITS[rule])
        if matched != scenario.matched_rules:
            raise ValueError(f"Incorrect rule expectations: {scenario.case_id}")
        if scenario.submit_to_history_after_evaluation:
            history.append(scenario.current)


def request(transfer: Transfer) -> dict:
    return {
        "requestId": f"request:{transfer.event_id}",
        "idempotencyKey": f"risk:{transfer.event_id}",
        "event": {
            "eventId": transfer.event_id, "operationId": transfer.operation_id,
            "source": SOURCE, "eventType": "money_movement.transfer", "schemaVersion": 1,
            "eventTime": {"value": iso_time(transfer.time), "precision": "MILLISECOND"},
            "data": {"fromAccountId": transfer.sender, "toAccountId": transfer.recipient,
                     "amount": transfer.amount, "currency": "EUR"},
        },
    }


def derived_event_id(source_event_id: str, direction: str) -> str:
    encoded = base64.urlsafe_b64encode(source_event_id.encode()).decode().rstrip("=")
    return f"transfer:v1:{encoded}:{direction}"


def clickhouse_time(value: datetime) -> str:
    return value.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]


def movement_rows(transfer: Transfer) -> list[dict]:
    timestamp = clickhouse_time(transfer.time)
    return [{
        "event_id": derived_event_id(transfer.event_id, direction),
        "source_event_id": transfer.event_id, "operation_id": transfer.operation_id,
        "correlation_id": None, "source": SOURCE,
        "event_type": f"money_movement.transfer.{direction}", "schema_version": 1,
        "account_id": account,
        "counterparty_account_id": transfer.recipient if direction == "out" else transfer.sender,
        "amount": transfer.amount, "currency": "EUR",
        "event_time": timestamp, "received_at": timestamp,
    } for direction, account in (("out", transfer.sender), ("in", transfer.recipient))]


def sql_value(column: str, value) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, int):
        return str(value)
    literal = "'" + value.replace("\\", "\\\\").replace("'", "\\'") + "'"
    return f"toDateTime64({literal}, 3, 'UTC')" if column in ("event_time", "received_at") else literal


def write_jsonl(path: Path, records: list[dict]) -> None:
    path.write_text("".join(json.dumps(row, separators=(",", ":")) + "\n" for row in records),
                    encoding="utf-8", newline="\n")


def insert_movements_sql(rows: list[dict]) -> str:
    columns = list(rows[0])
    values = ["(" + ", ".join(sql_value(column, row[column]) for column in columns) + ")"
              for row in rows]
    return ("INSERT INTO account_asset_movements (" + ", ".join(columns) + ") VALUES\n"
            + ",\n".join(values) + ";\n")


def generate(output: Path, run_id: str, as_of: datetime, overwrite: bool = False, *,
             suite: str = "demo", seed: int = DEFAULT_SEED) -> dict:
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", run_id):
        raise ValueError("run-id must contain 1-64 letters, digits, underscores or hyphens")
    if as_of.tzinfo is None or as_of.utcoffset() is None:
        raise ValueError("as-of must include Z or a UTC offset")
    as_of = as_of.astimezone(timezone.utc)
    if as_of.microsecond % 1000:
        raise ValueError("as-of must have at most millisecond precision")
    if suite not in ("core", "demo"):
        raise ValueError("suite must be core or demo")
    scenarios = (build_demo_scenarios(run_id, as_of, seed) if suite == "demo"
                 else build_scenarios(run_id, as_of))
    validate(scenarios)
    if not overwrite and any((output / name).exists() for name in FILES):
        raise ValueError("Output files already exist; use --overwrite to regenerate them")
    schema = (Path(__file__).resolve().parents[1] / "src/main/resources/db/clickhouse"
              / "account_asset_movements.sql").read_text(encoding="utf-8")
    rows = [row for scenario in scenarios for transfer in scenario.history
            for row in movement_rows(transfer)]
    expected = [{
        "caseId": s.case_id, "description": s.description,
        "requestId": f"request:{s.current.event_id}", "eventId": s.current.event_id,
        "expectedHistory": {"transfer-out-amount-24h": s.expected_amount,
                            "transfer-out-count-24h": s.expected_count},
        "expectedProjectedAmount24h": s.expected_amount + s.current.amount,
        "expectedProjectedCount24h": s.expected_count + 1,
        "expectedHttpStatus": 200, "expectedStatus": "COMPLETED",
        "expectedAction": "BLOCK" if s.matched_rules else "ALLOW",
        "expectedMatchedRuleIds": list(s.matched_rules),
    } for s in scenarios]
    history = [item for scenario in scenarios for item in scenario.history]
    for entry, scenario in zip(expected, scenarios, strict=True):
        entry["expectedHistory"], entry["expectedProjected"] = scenario_features(scenario, history)
        if scenario.submit_to_history_after_evaluation:
            entry["seedAfterEvaluation"] = movement_rows(scenario.current)
            history.append(scenario.current)
    manifest = {
        "generatorVersion": 3, "runId": run_id, "asOf": iso_time(as_of),
        "suite": suite, "seed": seed,
        "scenarioCount": len(scenarios), "historyRowCount": len(rows),
        "stagedHistoryRowCount": sum(len(entry.get("seedAfterEvaluation", ())) for entry in expected),
        "expectedActions": dict(Counter(entry["expectedAction"] for entry in expected)),
        "expectedAlertsByRule": {rule: sum(rule in s.matched_rules for s in scenarios) for rule in LIMITS},
        "currency": "EUR", "amountUnit": "EUR cents for this fixture; no service conversion",
        "thresholds": LIMITS, "window": "[eventTime - 24 hours, eventTime)",
        "includeCurrentInProjectedTotals": True,
        "historySemantics": "submitted transfers, including blocked or unsuccessful submissions",
        "ruleSetVersion": "rules-v3",
        "requirements": [
            "Use a dedicated test database, initially empty, and load history once.",
            "Set the application's 24-hour amount limit to 500000.",
            "Set the count limit to 50 and single-transfer amount limit to 100000.",
            "Set 7-day limits to amount=2000000 and count=200, and both counterparty limits to 20.",
            "Seed history externally: current API persistence is a placeholder.",
            "Evaluate requests in order and insert any seedAfterEvaluation rows before the next request.",
            "Expect policy outcomes, not confirmed-fraud labels; compare rule IDs as a set.",
        ],
    }
    sql = "-- Load once into a dedicated test database after schema.sql. No deletes or drops.\n"
    sql += insert_movements_sql(rows)
    output.mkdir(parents=True, exist_ok=True)
    write_jsonl(output / "history.jsonl", rows)
    write_jsonl(output / "requests.jsonl", [request(s.current) for s in scenarios])
    write_jsonl(output / "expected.jsonl", expected)
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (output / "schema.sql").write_text(schema, encoding="utf-8")
    (output / "seed.sql").write_text(sql, encoding="utf-8", newline="\n")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("target/synthetic-v1"))
    parser.add_argument("--run-id", default="synthetic-v1",
                        help="Namespace for IDs; change when loading another run into the same database")
    parser.add_argument("--as-of", default=DEFAULT_AS_OF,
                        help="Fixed evaluation timestamp with explicit offset, at millisecond precision")
    parser.add_argument("--suite", choices=("demo", "core"), default="demo",
                        help="Run the 200-case demo or the 46-case focused core suite")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="Random seed for demo variations")
    parser.add_argument("--overwrite", action="store_true", help="Replace the six generated files")
    args = parser.parse_args()
    try:
        as_of = datetime.fromisoformat(args.as_of.replace("Z", "+00:00"))
        manifest = generate(args.output, args.run_id, as_of, args.overwrite,
                            suite=args.suite, seed=args.seed)
    except (ValueError, OSError) as error:
        parser.exit(2, f"error: {error}\n")
    print(f"Generated {manifest['scenarioCount']} cases and {manifest['historyRowCount']} "
          f"history rows in {args.output.resolve()}")
    print("Expected results target all seven rules-v3 limits recorded in manifest.json.")


if __name__ == "__main__":
    main()
