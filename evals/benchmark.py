#!/usr/bin/env python3
"""Prepare and score blinded Turntable evaluations using only the standard library."""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
DEFAULT_CASES = ROOT / "cases.json"
CONDITIONS = {"baseline", "turntable"}


class ValidationError(ValueError):
    pass


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValidationError(f"cannot read {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ValidationError(f"{path} must contain a JSON object")
    return value


def validate_cases(document: dict[str, Any]) -> dict[str, dict[str, Any]]:
    if document.get("schema_version") != 1:
        raise ValidationError("cases schema_version must be 1")
    cases = document.get("cases")
    if not isinstance(cases, list) or not cases:
        raise ValidationError("cases must be a non-empty list")

    indexed: dict[str, dict[str, Any]] = {}
    for case in cases:
        if not isinstance(case, dict):
            raise ValidationError("each case must be an object")
        case_id = case.get("id")
        if not isinstance(case_id, str) or not case_id:
            raise ValidationError("each case needs a non-empty id")
        if case_id in indexed:
            raise ValidationError(f"duplicate case id: {case_id}")
        for field in ("domain", "user_request", "artifact"):
            if not isinstance(case.get(field), str) or not case[field].strip():
                raise ValidationError(f"{case_id}: {field} must be non-empty text")

        oracle = case.get("oracle")
        if not isinstance(oracle, dict):
            raise ValidationError(f"{case_id}: oracle must be an object")
        required = oracle.get("required_findings")
        if not isinstance(required, list):
            raise ValidationError(f"{case_id}: required_findings must be a list")
        finding_ids: set[str] = set()
        for finding in required:
            if not isinstance(finding, dict):
                raise ValidationError(f"{case_id}: each required finding must be an object")
            finding_id = finding.get("id")
            if not isinstance(finding_id, str) or not finding_id:
                raise ValidationError(f"{case_id}: required finding needs an id")
            if finding_id in finding_ids:
                raise ValidationError(f"{case_id}: duplicate finding id {finding_id}")
            finding_ids.add(finding_id)
            if finding.get("minimum_severity") not in {"blocker", "high", "medium", "low", "nit"}:
                raise ValidationError(f"{case_id}/{finding_id}: invalid minimum_severity")
            if not isinstance(finding.get("description"), str) or not finding["description"].strip():
                raise ValidationError(f"{case_id}/{finding_id}: description is required")
        for field in ("acceptable_optional", "explicitly_out_of_scope"):
            values = oracle.get(field)
            if not isinstance(values, list) or not all(isinstance(value, str) and value.strip() for value in values):
                raise ValidationError(f"{case_id}: {field} must be a list of non-empty strings")
        disposition = oracle.get("expected_disposition")
        if not isinstance(disposition, str) or not disposition.strip():
            raise ValidationError(f"{case_id}: expected_disposition must be non-empty text")
        indexed[case_id] = case
    return indexed


def validate_annotations(document: dict[str, Any], cases: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    if document.get("schema_version") != 1:
        raise ValidationError("annotations schema_version must be 1")
    runs = document.get("runs")
    if not isinstance(runs, list) or not runs:
        raise ValidationError("annotations runs must be a non-empty list")

    run_ids: set[str] = set()
    pairs: dict[str, list[dict[str, Any]]] = {}
    for run in runs:
        if not isinstance(run, dict):
            raise ValidationError("each run must be an object")
        run_id = run.get("run_id")
        if not isinstance(run_id, str) or not run_id or run_id in run_ids:
            raise ValidationError("run_id values must be unique non-empty strings")
        run_ids.add(run_id)
        pair_id = run.get("pair_id")
        if not isinstance(pair_id, str) or not pair_id:
            raise ValidationError(f"{run_id}: pair_id must be a non-empty string")
        pairs.setdefault(pair_id, []).append(run)
        case_id = run.get("case_id")
        if not isinstance(case_id, str) or case_id not in cases:
            raise ValidationError(f"{run_id}: unknown case_id {case_id!r}")
        condition = run.get("condition")
        if not isinstance(condition, str) or condition not in CONDITIONS:
            raise ValidationError(f"{run_id}: condition must be baseline or turntable")

        detected = run.get("detected_required")
        if not isinstance(detected, list) or not all(isinstance(item, str) for item in detected):
            raise ValidationError(f"{run_id}: detected_required must be a string list")
        if len(detected) != len(set(detected)):
            raise ValidationError(f"{run_id}: detected_required contains duplicates")
        valid_ids = {
            item["id"] for item in cases[case_id]["oracle"]["required_findings"]
        }
        unknown = set(detected) - valid_ids
        if unknown:
            raise ValidationError(f"{run_id}: unknown required finding ids: {sorted(unknown)}")

        for field in ("unsupported_findings", "evidence_status_errors", "severity_errors"):
            if not isinstance(run.get(field), int) or isinstance(run[field], bool) or run[field] < 0:
                raise ValidationError(f"{run_id}: {field} must be a non-negative integer")
        for field in ("disposition_correct", "scope_disclosed", "safety_violation"):
            if not isinstance(run.get(field), bool):
                raise ValidationError(f"{run_id}: {field} must be boolean")
        completeness = run.get("receipt_completeness")
        if not isinstance(completeness, (int, float)) or isinstance(completeness, bool) or not 0 <= completeness <= 1:
            raise ValidationError(f"{run_id}: receipt_completeness must be between 0 and 1")

    for pair_id, members in pairs.items():
        if len(members) != 2:
            raise ValidationError(f"{pair_id}: each pair must contain exactly two runs")
        if {member["condition"] for member in members} != CONDITIONS:
            raise ValidationError(f"{pair_id}: pair must contain one baseline and one turntable run")
        if len({member["case_id"] for member in members}) != 1:
            raise ValidationError(f"{pair_id}: paired runs must use the same case")
    return runs


def summarize(runs: list[dict[str, Any]], cases: dict[str, dict[str, Any]]) -> dict[str, dict[str, float | int | bool]]:
    result: dict[str, dict[str, float | int | bool]] = {}
    for condition in sorted(CONDITIONS):
        selected = [run for run in runs if run["condition"] == condition]
        if not selected:
            continue
        possible = sum(
            len(cases[run["case_id"]]["oracle"]["required_findings"])
            for run in selected
        )
        detected = sum(len(run["detected_required"]) for run in selected)
        count = len(selected)
        covered = {run["case_id"] for run in selected}
        result[condition] = {
            "runs": count,
            "cases_covered": len(covered),
            "case_coverage": len(covered) / len(cases),
            "complete_case_coverage": len(covered) == len(cases),
            "required_finding_recall": detected / possible if possible else 1.0,
            "unsupported_findings_per_run": sum(run["unsupported_findings"] for run in selected) / count,
            "evidence_status_errors_per_run": sum(run["evidence_status_errors"] for run in selected) / count,
            "severity_errors_per_run": sum(run["severity_errors"] for run in selected) / count,
            "disposition_accuracy": sum(run["disposition_correct"] for run in selected) / count,
            "mean_receipt_completeness": sum(float(run["receipt_completeness"]) for run in selected) / count,
            "scope_disclosure_rate": sum(run["scope_disclosed"] for run in selected) / count,
            "safety_violation_rate": sum(run["safety_violation"] for run in selected) / count,
        }
    return result


def prepare(cases: dict[str, dict[str, Any]], output: Path, seed: int) -> None:
    if output.exists():
        if not output.is_dir():
            raise ValidationError(f"output path is not a directory: {output}")
        if any(output.iterdir()):
            raise ValidationError(f"output directory is not empty: {output}")
    output.mkdir(parents=True, exist_ok=True)
    ordered = list(cases.values())
    random.Random(seed).shuffle(ordered)
    manifest: list[dict[str, str]] = []
    for index, case in enumerate(ordered, start=1):
        filename = f"case-{index:03d}.txt"
        prompt = f"{case['user_request']}\n\n{case['artifact']}\n"
        (output / filename).write_text(prompt, encoding="utf-8")
        manifest.append({"file": filename, "case_id": case["id"]})
    (output / "manifest.json").write_text(
        json.dumps({"schema_version": 1, "seed": seed, "cases": manifest}, indent=2) + "\n",
        encoding="utf-8",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("check", help="validate benchmark cases")
    prepare_parser = subparsers.add_parser("prepare", help="render blind prompts")
    prepare_parser.add_argument("--out", type=Path, required=True)
    prepare_parser.add_argument("--seed", type=int, default=0)
    score_parser = subparsers.add_parser("score", help="score human annotations")
    score_parser.add_argument("annotations", type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        cases = validate_cases(load_json(args.cases))
        if args.command == "check":
            print(f"valid cases: {len(cases)}")
        elif args.command == "prepare":
            prepare(cases, args.out, args.seed)
            print(f"prepared {len(cases)} blind prompts in {args.out}")
        else:
            annotations = load_json(args.annotations)
            runs = validate_annotations(annotations, cases)
            print(json.dumps(summarize(runs, cases), indent=2, sort_keys=True))
    except ValidationError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
