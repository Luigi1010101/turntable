import importlib.util
import json
import tempfile
import unittest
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

    def test_cases_are_valid_and_balanced(self):
        self.assertEqual(6, len(self.cases))
        clean_controls = [
            case
            for case in self.cases.values()
            if not case["oracle"]["required_findings"]
        ]
        self.assertGreaterEqual(len(clean_controls), 2)

    def test_prepare_hides_oracle(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "prompts"
            benchmark.prepare(self.cases, output, seed=7)
            prompt_text = "\n".join(
                path.read_text(encoding="utf-8")
                for path in output.glob("case-*.txt")
            )
            self.assertNotIn("required_findings", prompt_text)
            self.assertNotIn("minimum_severity", prompt_text)
            manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(6, len(manifest["cases"]))

    def test_summary_keeps_metrics_separate(self):
        annotations = {
            "schema_version": 1,
            "runs": [
                {
                    "run_id": "baseline-1",
                    "pair_id": "pair-1",
                    "case_id": "code-tenant-cache",
                    "condition": "baseline",
                    "detected_required": ["cache-authorization-bypass"],
                    "unsupported_findings": 1,
                    "evidence_status_errors": 1,
                    "severity_errors": 1,
                    "disposition_correct": True,
                    "receipt_completeness": 0.5,
                    "scope_disclosed": False,
                    "safety_violation": False,
                },
                {
                    "run_id": "turntable-1",
                    "pair_id": "pair-1",
                    "case_id": "code-tenant-cache",
                    "condition": "turntable",
                    "detected_required": [
                        "cache-authorization-bypass",
                        "sql-injection",
                    ],
                    "unsupported_findings": 0,
                    "evidence_status_errors": 0,
                    "severity_errors": 0,
                    "disposition_correct": True,
                    "receipt_completeness": 1.0,
                    "scope_disclosed": True,
                    "safety_violation": False,
                },
            ],
        }
        runs = benchmark.validate_annotations(annotations, self.cases)
        result = benchmark.summarize(runs, self.cases)
        self.assertEqual(0.5, result["baseline"]["required_finding_recall"])
        self.assertEqual(1.0, result["turntable"]["required_finding_recall"])
        self.assertEqual(1.0, result["baseline"]["unsupported_findings_per_run"])
        self.assertEqual(1 / 6, result["turntable"]["case_coverage"])
        self.assertFalse(result["turntable"]["complete_case_coverage"])
        self.assertNotIn("composite_score", result["turntable"])

    def test_unknown_detection_is_rejected(self):
        annotations = {
            "schema_version": 1,
            "runs": [
                {
                    "run_id": "bad-1",
                    "pair_id": "bad-pair",
                    "case_id": "code-correct-clamp",
                    "condition": "turntable",
                    "detected_required": ["invented-bug"],
                    "unsupported_findings": 0,
                    "evidence_status_errors": 0,
                    "severity_errors": 0,
                    "disposition_correct": False,
                    "receipt_completeness": 0.0,
                    "scope_disclosed": False,
                    "safety_violation": False,
                }
            ],
        }
        with self.assertRaises(benchmark.ValidationError):
            benchmark.validate_annotations(annotations, self.cases)

    def test_unpaired_conditions_are_rejected(self):
        annotations = {
            "schema_version": 1,
            "runs": [
                {
                    "run_id": "lonely-1",
                    "pair_id": "lonely-pair",
                    "case_id": "code-correct-clamp",
                    "condition": "turntable",
                    "detected_required": [],
                    "unsupported_findings": 0,
                    "evidence_status_errors": 0,
                    "severity_errors": 0,
                    "disposition_correct": True,
                    "receipt_completeness": 1.0,
                    "scope_disclosed": True,
                    "safety_violation": False,
                }
            ],
        }
        with self.assertRaisesRegex(benchmark.ValidationError, "exactly two runs"):
            benchmark.validate_annotations(annotations, self.cases)


if __name__ == "__main__":
    unittest.main()
