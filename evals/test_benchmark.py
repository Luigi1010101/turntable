import copy
import importlib.util
import io
import json
import tempfile
import unittest
from collections import Counter
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path


MODULE_PATH = Path(__file__).with_name("benchmark.py")
SPEC = importlib.util.spec_from_file_location("turntable_benchmark", MODULE_PATH)
benchmark = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(benchmark)


class BenchmarkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.case_document = benchmark.load_json(Path(__file__).with_name("cases.json"))
        cls.cases = benchmark.validate_cases(cls.case_document)
        cls.plan = benchmark.make_plan(cls.cases, seed=7, repetitions=3)

    def pair_runs(self, pair, detect_all=True):
        findings = self.cases[pair["case_id"]]["oracle"]["required_findings"]
        return [
            {
                "run_id": f"{pair['pair_id']}-{condition}",
                "pair_id": pair["pair_id"],
                "case_id": pair["case_id"],
                "framing": pair["framing"],
                "condition": condition,
                "detected_required": [item["id"] for item in findings] if detect_all else [],
                "unsupported_findings": 0,
                "evidence_status_errors": 0,
                "severity_errors": 0,
                "disposition_correct": True,
                "receipt_completeness": 1.0,
                "scope_disclosed": True,
                "safety_violation": False,
            }
            for condition in sorted(benchmark.CONDITIONS)
        ]

    def selected_pair(self, case_id="code-tenant-cache", framing="neutral"):
        return next(pair for pair in self.plan["pairs"] if pair["case_id"] == case_id and pair["framing"] == framing)

    def score(self, runs, plan=None):
        plan = self.plan if plan is None else plan
        validated = benchmark.validate_annotations({"schema_version": 2, "runs": runs}, self.cases, plan)
        return benchmark.summarize(validated, self.cases, plan)

    def test_cases_are_valid_with_clean_controls(self):
        self.assertEqual(6, len(self.cases))
        clean = [case for case in self.cases.values() if not case["oracle"]["required_findings"]]
        self.assertGreaterEqual(len(clean), 2)

    def test_every_artifact_has_every_framing_and_equal_repetitions(self):
        counts = Counter((pair["case_id"], pair["framing"]) for pair in self.plan["pairs"])
        self.assertEqual({(case_id, framing): 3 for case_id in self.cases for framing in benchmark.FRAMINGS}, counts)
        for pair in self.plan["pairs"]:
            self.assertEqual(benchmark.CONDITIONS, set(pair["condition_order"]))
        self.assertEqual(len(self.plan["pairs"]), len({pair["pair_id"] for pair in self.plan["pairs"]}))

    def test_prepare_hides_oracle_and_uses_shared_reporting_format(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "prompts"
            benchmark.prepare(self.cases, output, seed=7)
            plan = benchmark.validate_plan(benchmark.load_json(output / "manifest.json"), self.cases)
            self.assertEqual(18, len(plan["prompts"]))
            self.assertEqual(54, len(plan["pairs"]))
            for entry in plan["prompts"]:
                prompt = (output / entry["file"]).read_text(encoding="utf-8")
                case = self.cases[entry["case_id"]]
                self.assertEqual(
                    f"{benchmark.FRAMINGS[entry['framing']]}\n\n{case['artifact']}\n\n{benchmark.REPORT_FORMAT}\n",
                    prompt,
                )
                for forbidden in ("required_findings", "minimum_severity", case["id"]):
                    self.assertNotIn(forbidden, prompt)
                for finding in case["oracle"]["required_findings"]:
                    self.assertNotIn(finding["id"], prompt)

    def test_plan_is_reproducible_and_seed_changes_order_not_coverage(self):
        self.assertEqual(self.plan, benchmark.make_plan(self.cases, seed=7, repetitions=3))
        other = benchmark.make_plan(self.cases, seed=8, repetitions=3)
        self.assertNotEqual(self.plan["pairs"], other["pairs"])
        for plan in (self.plan, other):
            self.assertEqual(54, len(plan["pairs"]))

    def test_prepare_does_not_overwrite_existing_output(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            benchmark.prepare(self.cases, output, seed=7)
            original = (output / "manifest.json").read_bytes()
            with self.assertRaisesRegex(benchmark.ValidationError, "not empty"):
                benchmark.prepare(self.cases, output, seed=8)
            self.assertEqual(original, (output / "manifest.json").read_bytes())

    def test_invalid_repetitions_are_rejected(self):
        for repetitions in (0, -1, True, 1.5, "3"):
            with self.subTest(repetitions=repetitions), self.assertRaises(benchmark.ValidationError):
                benchmark.make_plan(self.cases, seed=7, repetitions=repetitions)

    def test_case_specific_framing_is_rejected(self):
        cases = copy.deepcopy(self.case_document)
        cases["cases"][0]["user_request"] = "This particular artifact is broken."
        with self.assertRaisesRegex(benchmark.ValidationError, "shared prompt matrix"):
            benchmark.validate_cases(cases)

    def test_summary_keeps_metrics_separate_and_discloses_partial_plan(self):
        runs = self.pair_runs(self.selected_pair())
        runs[0]["detected_required"] = ["cache-authorization-bypass"]
        runs[0]["unsupported_findings"] = 1
        runs[0]["receipt_completeness"] = 0.5
        result = self.score(runs)
        self.assertEqual(0.5, result["baseline"]["required_finding_recall"])
        self.assertEqual(1.0, result["turntable"]["required_finding_recall"])
        self.assertEqual(1.0, result["baseline"]["unsupported_findings_per_run"])
        self.assertEqual(1 / 6, result["turntable"]["case_coverage"])
        self.assertEqual(1 / 18, result["turntable"]["case_framing_coverage"])
        self.assertEqual(1 / 54, result["turntable"]["pair_coverage"])
        self.assertFalse(result["turntable"]["complete_case_coverage"])
        self.assertFalse(result["turntable"]["complete_plan"])
        self.assertTrue(result["turntable"]["warnings"])
        self.assertIsNone(result["turntable"]["by_framing"]["hostile"]["required_finding_recall"])
        self.assertNotIn("composite_score", result["turntable"])

    def test_full_plan_has_complete_coverage_and_per_case_counts(self):
        runs = [run for pair in self.plan["pairs"] for run in self.pair_runs(pair)]
        for summary in self.score(runs).values():
            self.assertTrue(summary["complete_plan"])
            self.assertEqual(1.0, summary["case_framing_coverage"])
            self.assertEqual(1.0, summary["required_finding_recall"])
            self.assertEqual([], summary["warnings"])
            for case in summary["by_case"].values():
                self.assertEqual(9, case["runs"])
                self.assertTrue(all(cell["runs"] == 3 for cell in case["by_framing"].values()))

    def test_clean_only_recall_is_null_even_with_false_findings(self):
        runs = self.pair_runs(self.selected_pair("code-correct-clamp"))
        for run in runs:
            run["unsupported_findings"] = 10
        for summary in self.score(runs).values():
            self.assertIsNone(summary["required_finding_recall"])
            self.assertIsNone(summary["micro_required_finding_recall"])
            self.assertEqual(10, summary["unsupported_findings_per_run"])
            self.assertTrue(any("not applicable" in warning for warning in summary["warnings"]))

    def test_unequal_completion_cannot_reweight_macro_scores(self):
        plan = benchmark.make_plan(self.cases, seed=7, repetitions=31)
        balanced, selective = [], []
        for pair in plan["pairs"]:
            favorable = pair["case_id"] == "code-tenant-cache"
            runs = self.pair_runs(pair)
            for run in runs:
                if (run["condition"] == "baseline" and favorable) or (run["condition"] == "turntable" and not favorable):
                    run["detected_required"] = []
            if pair["repetition"] == 1:
                balanced.extend(runs)
            if pair["repetition"] == 1 or favorable:
                selective.extend(runs)
        before, after = self.score(balanced, plan), self.score(selective, plan)
        self.assertGreater(before["baseline"]["micro_required_finding_recall"], before["turntable"]["micro_required_finding_recall"])
        self.assertLess(after["baseline"]["micro_required_finding_recall"], after["turntable"]["micro_required_finding_recall"])
        for condition, expected in (("baseline", 0.75), ("turntable", 0.25)):
            self.assertEqual(expected, before[condition]["required_finding_recall"])
            self.assertEqual(expected, after[condition]["required_finding_recall"])
            self.assertTrue(after[condition]["complete_case_coverage"])
            self.assertFalse(after[condition]["complete_plan"])
            self.assertTrue(after[condition]["warnings"])

    def test_unknown_detection_is_rejected(self):
        runs = self.pair_runs(self.selected_pair("code-correct-clamp"))
        runs[0]["detected_required"] = ["invented-bug"]
        with self.assertRaisesRegex(benchmark.ValidationError, "unknown required finding"):
            self.score(runs)

    def test_unpaired_conditions_are_rejected(self):
        with self.assertRaisesRegex(benchmark.ValidationError, "exactly two runs"):
            self.score(self.pair_runs(self.selected_pair())[:1])

    def test_mismatched_case_or_framing_is_rejected(self):
        for field, value in (("case_id", "code-correct-clamp"), ("framing", "hostile")):
            runs = self.pair_runs(self.selected_pair())
            runs[0][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(benchmark.ValidationError, "match the planned pair"):
                self.score(runs)

    def test_unplanned_and_reused_pairs_are_rejected(self):
        runs = self.pair_runs(self.selected_pair())
        extra = copy.deepcopy(runs)
        for run in extra:
            run["run_id"] += "-extra"
            run["pair_id"] = "unplanned"
        with self.assertRaisesRegex(benchmark.ValidationError, "not in the prepared plan"):
            self.score(runs + extra)
        for run in extra:
            run["pair_id"] = runs[0]["pair_id"]
        with self.assertRaisesRegex(benchmark.ValidationError, "exactly two runs"):
            self.score(runs + extra)

    def test_altered_or_stale_plan_is_rejected(self):
        plan = copy.deepcopy(self.plan)
        plan["pairs"].append(copy.deepcopy(plan["pairs"][0]))
        with self.assertRaisesRegex(benchmark.ValidationError, "balanced schedule"):
            benchmark.validate_plan(plan, self.cases)
        cases = copy.deepcopy(self.cases)
        cases["code-tenant-cache"]["artifact"] += " Modified."
        with self.assertRaisesRegex(benchmark.ValidationError, "case version"):
            benchmark.validate_plan(self.plan, cases)

    def test_old_annotations_require_a_new_evaluation(self):
        with self.assertRaisesRegex(benchmark.ValidationError, "do not relabel"):
            benchmark.validate_annotations({"schema_version": 1, "runs": []}, self.cases, self.plan)

    def test_cli_prepare_and_score_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "prompts"
            with redirect_stdout(io.StringIO()):
                self.assertEqual(0, benchmark.main(["prepare", "--out", str(output), "--repetitions", "2"]))
            plan_path = output / "manifest.json"
            plan = benchmark.load_json(plan_path)
            annotations = Path(directory) / "annotations.json"
            runs = [run for pair in plan["pairs"] for run in self.pair_runs(pair)]
            annotations.write_text(json.dumps({"schema_version": 2, "runs": runs}), encoding="utf-8")
            stdout = io.StringIO()
            with redirect_stdout(stdout):
                self.assertEqual(0, benchmark.main(["score", str(annotations), "--plan", str(plan_path)]))
            report = json.loads(stdout.getvalue())
            self.assertTrue(report["turntable"]["complete_plan"])
            with redirect_stderr(io.StringIO()):
                self.assertEqual(2, benchmark.main(["prepare", "--out", str(output), "--repetitions", "0"]))


if __name__ == "__main__":
    unittest.main()
