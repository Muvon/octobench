import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from dataclasses import asdict
from pathlib import Path
from unittest.mock import patch

from scoring.efficiency import extract_efficiency
from scripts import gold_scorecard


class GoldSequentialTest(unittest.TestCase):
    def test_freehand_loads_one_shot_and_sequence_without_inventing_trace_metrics(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "results-freehand-r1" / "run" / "results.json"
            path.parent.mkdir(parents=True)
            tokens = {"input": 100, "cached_input": 20, "output": 30, "reasoning": 10}
            records = [
                {
                    "case_id": "js_example", "setup": "test", "model": "gpt-6.3-astra",
                    "provider": "freehand", "result": {"elapsed_ms": 1400},
                    "tokens": tokens, "cost_usd": 0.015,
                    "scripts": {"validate": {"exit_code": 0}},
                },
                {
                    "sequence_id": "longrun_js_example", "benchmark_model": "gpt-6.3-astra",
                    "provider": "freehand", "turns": [
                        {
                            "turn": 1, "status": "completed", "tokens": tokens,
                            "provider": {"elapsed_ms": 2600}, "cost_usd": 0.025,
                            "validation": {"passed": True},
                        },
                    ],
                },
            ]
            path.write_text(json.dumps({"results": records}), encoding="utf-8")
            items = gold_scorecard.load_column(str(path), None)["r1"]
            self.assertEqual(set(items), {"oneshot:js_example", "longrun:longrun_js_example:1"})
            for item, elapsed in zip(items.values(), (1400, 2600)):
                self.assertTrue(item.passed)
                self.assertEqual(item.total_tokens, 160)
                metrics = asdict(item.efficiency)
                self.assertEqual(metrics.pop("wall_ms"), elapsed)
                self.assertTrue(all(value is None for value in metrics.values()), metrics)
            with self.assertRaisesRegex(ValueError, "unsupported efficiency provider"):
                extract_efficiency("unrecognized", path.parent, 1400)
            with self.assertRaisesRegex(ValueError, "wall_ms must be non-negative"):
                extract_efficiency("freehand", path.parent, -1)

            records[1]["turns"][0]["tokens"] = dict(tokens, output=None, reasoning=None)
            path.write_text(json.dumps({"results": records}), encoding="utf-8")
            report = gold_scorecard.render(
                [("freehand", gold_scorecard.load_column(str(path), None))], mode="sequential",
            )
            self.assertIn("| efficiency — all attempts — active share | **UNKNOWN** |", report)
            self.assertIn("| efficiency — all attempts — output tokens | **UNKNOWN** |", report)
            self.assertIn("| efficiency — all attempts — total tokens | **UNKNOWN** |", report)
            self.assertIn("| efficiency — all attempts — fresh input tokens | 200", report)

    def test_sequential_four_columns_and_incomplete_data(self):
        case = gold_scorecard.Item(
            key="oneshot:js_example", kind="oneshot", sequence_id=None, passed=True,
            judge=None, cost=0.10, fresh_input=100, cache_read=20, output=30,
            reasoning=10, elapsed_ms=36_000, efficiency=None,
        )
        other = gold_scorecard.Item(
            key="oneshot:js_other", kind="oneshot", sequence_id=None, passed=False,
            judge=None, cost=None, fresh_input=0, cache_read=0, output=0,
            reasoning=None, elapsed_ms=72_000, efficiency=None,
            missing_token_fields=frozenset({"fresh_input", "cache_read", "output"}),
        )
        columns = [
            ("octomind", {"r1": {case.key: case, other.key: other}}),
            ("freehand", {"r1": {case.key: case}}),
            ("codex", {"r1": {case.key: case}, "r2": {case.key: case}}),
            ("pi", {"r1": {case.key: case}}),
        ]
        argv = ["gold_scorecard.py", "--sequential", *(f"{label}={label}" for label, _ in columns)]
        stdout = io.StringIO()
        with patch.object(gold_scorecard.sys, "argv", argv), patch.object(
            gold_scorecard, "load_column", side_effect=[rounds for _, rounds in columns],
        ), patch.object(gold_scorecard, "_write_marker_block") as write, patch.object(
            gold_scorecard, "_relative_rows",
        ) as relative_rows, redirect_stdout(stdout):
            gold_scorecard.main()
        write.assert_not_called()
        relative_rows.assert_not_called()
        report = stdout.getvalue()
        self.assertIn("Internal sequential GOLD comparison", report)
        self.assertIn("not for publication", report)
        self.assertIn("| metric | octomind | freehand | codex | pi |", report)
        self.assertIn("| observed coverage — scored item-rounds | 2/3 | 1/3 | 2/3 | 1/3 |", report)
        self.assertIn("| matched coverage — solved by every column | 1/2 | 1/1 | 1/2 | 1/1 |", report)
        self.assertIn("1/2 pooled", report)
        self.assertIn("UNKNOWN cost", report)
        self.assertIn("| efficiency — all attempts — total tokens | **UNKNOWN** | 160", report)
        self.assertIn("| efficiency — all attempts — agent time | 0.03h (0.03h–0.03h) | 0.01h", report)
        self.assertNotIn("relative time index", report)
        self.assertNotIn("efficiency-only headline", report)
        self.assertNotIn("paired matched", report)

        missing = gold_scorecard.render(columns[:-1] + [("pi", {"r1": {}})], mode="sequential")
        self.assertIn("| matched coverage — solved by every column | 0/2 | 0/1 | 0/2 | 0/0 |", missing)
        self.assertIn("| efficiency — matched work — cost | - | - | - | - |", missing)

        ordinary = gold_scorecard.render(columns)
        self.assertIn("relative time index", ordinary)
        self.assertIn("efficiency-only headline", ordinary)
        self.assertNotIn("Internal sequential GOLD comparison", ordinary)

    def test_sequential_separates_unresolved_records_from_validation_misses(self):
        tokens = {"input": 5, "cached_input": 0, "output": 1, "reasoning": 0}
        oneshot = {
            "setup": "test", "provider": "freehand", "result": {"elapsed_ms": 1000},
            "cost_usd": 0.25, "tokens": tokens,
        }
        turn = {
            "status": "completed", "provider": {"elapsed_ms": 1000, "exit_code": 0},
            "validation": {"passed": True}, "cost_usd": 0.25, "tokens": tokens,
        }
        sequence = {
            "sequence_id": "longrun_js_example", "provider": "freehand",
            "benchmark_model": "gpt-6.3-astra",
        }
        records = [
            dict(oneshot, case_id="js_pass", container_oom_kills=0,
                 scoring={"validation_failed": False}),
            dict(oneshot, case_id="js_miss", scoring={"validation_failed": True}),
            dict(oneshot, case_id="js_provider", infra_failed=True),
            dict(oneshot, case_id="js_setup", scripts={"setup": {"exit_code": 2}}),
            dict(oneshot, case_id="js_timeout", timed_out=True),
            dict(oneshot, case_id="js_oom", timed_out=True, container_oom_kills=1),
            dict(sequence, infra_failed=True, error="sequence_timeout", turns=[
                dict(turn, turn=1),
                dict(turn, turn=2, validation={"passed": False}),
                dict(turn, turn=3, infra_failed=True),
                dict(turn, turn=4, status="killed_by_sequence_cap"),
                dict(turn, turn=5, status="not_run"),
                dict(turn, turn=6, status="unscored"),
            ]),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "results-freehand-r1" / "run" / "results.json"
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps({"results": records}), encoding="utf-8")
            columns = [("freehand", gold_scorecard.load_column(str(path), None))]

        report = gold_scorecard.render(columns, mode="sequential")
        self.assertIn("| observed coverage — scored item-rounds | 4/11 |", report)
        self.assertIn("| unresolved infrastructure — item-rounds | 4 |", report)
        self.assertIn("| timeout — item-rounds | 2 |", report)
        self.assertIn("| not_run — item-rounds | 1 |", report)
        self.assertIn("| matched coverage — solved by every column | 2/4 |", report)
        self.assertIn("| efficiency — matched work — cost | $0.50", report)
        self.assertIn("| efficiency — all attempts — cost | $2.50", report)
        for name in ("one-shot pass rate", "long-run turns passed/total"):
            self.assertRegex(report, rf"solve — {name} [^\n]*· 1/2 pooled")

        ordinary = gold_scorecard.render(columns)
        self.assertNotIn("unresolved infrastructure", ordinary)
        self.assertRegex(ordinary, r"solve — one-shot pass rate [^\n]*· 1/6 pooled")
        self.assertRegex(ordinary, r"solve — long-run turns passed/total [^\n]*· 3/5 pooled")

    def test_sequential_reports_sequence_setup_failure_without_inventing_turns(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "results-freehand-r1" / "run" / "results.json"
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps({"results": [{
                "sequence_id": "longrun_js_example", "provider": "freehand",
                "benchmark_model": "gpt-6.3-astra", "turns": [],
                "error": "setup_failed", "setup": {"exit_code": 2},
            }]}), encoding="utf-8")
            self.assertEqual(gold_scorecard.load_column(str(path), None), {"r1": {}})
            rounds = gold_scorecard.load_column(str(path), None, mode="sequential")

        report = gold_scorecard.render([("freehand", rounds)], mode="sequential")
        self.assertIn("| unresolved infrastructure — item-rounds | 1 |", report)
        self.assertIn("| solve — long-run turns passed/total | - |", report)
        self.assertIn("| efficiency — matched work — cost | - |", report)

    def test_invalid_sequential_flags_do_not_load_or_write(self):
        for args in (
            ["--sequential", "--markers=GOLD", "pi=result.json"],
            ["--markers=", "--sequential", "pi=result.json"],
            ["--sequential=true", "pi=result.json"],
            ["--sequential", "pi=first.json", "pi=second.json"],
        ):
            with self.subTest(args=args), patch.object(
                gold_scorecard.sys, "argv", ["gold_scorecard.py", *args],
            ), patch.object(gold_scorecard, "load_column") as load, patch.object(
                gold_scorecard, "_write_marker_block",
            ) as write:
                with self.assertRaises(SystemExit):
                    gold_scorecard.main()
                load.assert_not_called()
                write.assert_not_called()
