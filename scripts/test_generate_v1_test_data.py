"""Check fixture boundaries, wire identities, and reproducibility."""

import json
import tempfile
import unittest
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

import generate_v1_test_data as generator


class GeneratorTest(unittest.TestCase):
    def setUp(self):
        self.time = datetime(2026, 11, 10, 12, tzinfo=timezone.utc)
        self.scenarios = {s.case_id: s for s in generator.build_scenarios("test", self.time)}
        self.temp_root = Path(__file__).resolve().parents[1] / "target"
        self.temp_root.mkdir(exist_ok=True)

    def test_window_scope_and_duplicate_delivery(self):
        expected = {
            "cutoff-included": (500000, 6), "cutoff-excluded": (450000, 5),
            "same-time-excluded": (450000, 5), "future-excluded": (450000, 5),
            "duplicate-amount": (450000, 5), "duplicate-count": (49000, 49),
            "incoming-excluded": (450000, 5), "other-account-excluded": (450000, 5),
        }
        for case_id, totals in expected.items():
            with self.subTest(case=case_id):
                self.assertEqual(totals, generator.history_totals(self.scenarios[case_id]))
        generator.validate(list(self.scenarios.values()))

    def test_boundaries_and_all_combinations_are_covered(self):
        for rule, prefix in ((generator.AMOUNT_RULE, "amount"),
                             (generator.COUNT_RULE, "count"),
                             (generator.SINGLE_RULE, "single")):
            self.assertEqual((), self.scenarios[f"{prefix}-below"].matched_rules)
            self.assertEqual((), self.scenarios[f"{prefix}-equal"].matched_rules)
            self.assertEqual((rule,), self.scenarios[f"{prefix}-above"].matched_rules)
        self.assertEqual(8, len({frozenset(s.matched_rules) for s in list(self.scenarios.values())[:22]}))

    def test_adapter_compatible_identity_and_no_labels_in_request(self):
        transfer = generator.Transfer("evt-1", "op-1", "sender", "recipient", 123, self.time)
        rows = generator.movement_rows(transfer)
        self.assertEqual(["transfer:v1:ZXZ0LTE:out", "transfer:v1:ZXZ0LTE:in"],
                         [r["event_id"] for r in rows])
        self.assertEqual(["sender", "recipient"], [r["account_id"] for r in rows])
        payload = generator.request(transfer)
        self.assertEqual("money_movement.transfer", payload["event"]["eventType"])
        self.assertEqual(123, payload["event"]["data"]["amount"])
        self.assertNotIn("expected", json.dumps(payload))

    def test_generation_is_reproducible_and_refuses_accidental_overwrite(self):
        with tempfile.TemporaryDirectory(dir=self.temp_root) as tmp:
            first, second = Path(tmp) / "first", Path(tmp) / "second"
            manifest = generator.generate(first, "test", self.time)
            generator.generate(second, "test", self.time)
            self.assertEqual(200, manifest["scenarioCount"])
            self.assertEqual({"ALLOW": 132, "BLOCK": 68}, manifest["expectedActions"])
            self.assertEqual({generator.AMOUNT_RULE: 30, generator.COUNT_RULE: 26,
                              generator.SINGLE_RULE: 22, generator.AMOUNT_7D_RULE: 3,
                              generator.COUNT_7D_RULE: 2, generator.TARGET_RULE: 3,
                              generator.SOURCE_RULE: 3}, manifest["expectedAlertsByRule"])
            for filename in generator.FILES:
                self.assertEqual((first / filename).read_bytes(), (second / filename).read_bytes())
            requests = [json.loads(line) for line in (first / "requests.jsonl").read_text().splitlines()]
            expected = [json.loads(line) for line in (first / "expected.jsonl").read_text().splitlines()]
            self.assertEqual([r["requestId"] for r in requests], [e["requestId"] for e in expected])
            a, c, s = generator.AMOUNT_RULE, generator.COUNT_RULE, generator.SINGLE_RULE
            self.assertEqual({(): 132, (a,): 20, (c,): 16, (s,): 12, (a, c): 3,
                              (a, s): 3, (c, s): 3, (a, c, s): 3,
                              (generator.AMOUNT_7D_RULE,): 2, (generator.COUNT_7D_RULE,): 1,
                              (generator.TARGET_RULE,): 2, (generator.SOURCE_RULE,): 2,
                              tuple(generator.LIMITS): 1},
                             Counter(tuple(e["expectedMatchedRuleIds"]) for e in expected))
            with self.assertRaises(ValueError):
                generator.generate(first, "test", self.time)
            core = generator.generate(first, "test", self.time, overwrite=True, suite="core")
            self.assertEqual(46, core["scenarioCount"])
            self.assertEqual(0, core["stagedHistoryRowCount"])

    def test_rolling_window_requires_staging_the_blocked_submission(self):
        with tempfile.TemporaryDirectory(dir=self.temp_root) as tmp:
            folder = Path(tmp)
            generator.generate(folder, "test", self.time)
            requests = [json.loads(line) for line in (folder / "requests.jsonl").read_text().splitlines()]
            expected = [json.loads(line) for line in (folder / "expected.jsonl").read_text().splitlines()]
            c, d = requests[-2:]
            c_event, d_event = c["event"], d["event"]
            self.assertEqual(c_event["data"], d_event["data"])
            self.assertEqual(generator.iso_time(self.time + timedelta(minutes=1)),
                             d_event["eventTime"]["value"])
            seed = [json.loads(line) for line in (folder / "history.jsonl").read_text().splitlines()]
            self.assertNotIn(c_event["eventId"], {row["source_event_id"] for row in seed})
            c_result, d_result = expected[-2:]
            self.assertEqual(["rolling-window-c", "rolling-window-d"],
                             [c_result["caseId"], d_result["caseId"]])
            self.assertEqual(["BLOCK", "ALLOW"],
                             [c_result["expectedAction"], d_result["expectedAction"]])
            self.assertEqual([510_000, 490_000],
                             [c_result["expectedProjectedAmount24h"], d_result["expectedProjectedAmount24h"]])
            self.assertEqual({c_event["eventId"]},
                             {row["source_event_id"] for row in c_result["seedAfterEvaluation"]})

    def test_rejects_ambiguous_clock_or_run_id(self):
        with tempfile.TemporaryDirectory(dir=self.temp_root) as tmp:
            for run_id, clock in (("bad/id", self.time), ("test", self.time.replace(tzinfo=None)),
                                  ("test", self.time.replace(microsecond=1))):
                with self.subTest(run_id=run_id, clock=clock), self.assertRaises(ValueError):
                    generator.generate(Path(tmp), run_id, clock)

    def test_new_rule_boundaries_and_counterparty_membership(self):
        for rule, prefix in ((generator.AMOUNT_7D_RULE, "amount-7d"),
                             (generator.COUNT_7D_RULE, "count-7d"),
                             (generator.TARGET_RULE, "target-count"),
                             (generator.SOURCE_RULE, "source-count")):
            for suffix in ("below", "equal"):
                self.assertEqual((), self.scenarios[f"{prefix}-{suffix}"].matched_rules)
            self.assertEqual((rule,), self.scenarios[f"{prefix}-above"].matched_rules)
        for case, targets, sources in (
            ("existing-target-at-limit", 20, 0), ("repeated-target-payments", 1, 0),
            ("repeated-source-payments", 1, 1), ("self-transfer-new", 1, 1),
            ("self-transfer-existing", 1, 1),
        ):
            scenario = self.scenarios[case]
            _, projected = generator.scenario_features(scenario, scenario.history)
            self.assertEqual((targets, sources), (projected["targetCount24h"], projected["sourceCount24h"]))
        self.assertEqual(tuple(generator.LIMITS), self.scenarios["all-seven-rules"].matched_rules)


if __name__ == "__main__":
    unittest.main()
