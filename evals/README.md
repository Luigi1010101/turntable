# Turntable Evaluation Protocol

This benchmark compares an ordinary review with a Turntable review while keeping the expected findings hidden from both reviewers.

## Prepare

Validate and render the cases into a clean temporary directory:

```bash
python3 evals/benchmark.py check
python3 evals/benchmark.py prepare --out /tmp/turntable-eval --seed 0
```

`prepare` writes numbered prompt files and a manifest. It never writes the oracle into those prompts.

## Run Blind Reviews

For every rendered prompt:

1. Start two fresh contexts with the same model and settings.
2. Give one context only the rendered prompt and request an ordinary review without optional skills.
3. Give the other context the same prompt and explicitly invoke `$turntable`.
4. Do not expose this repository, `cases.json`, the oracle, previous outputs, or expected defects to either reviewer.
5. Save the raw outputs outside the repository, under a run identifier that records model, date, and settings.

Use multiple repetitions because model outputs vary. Randomize condition order when possible.

## Annotate

Have an evaluator who did not run the reviews compare each raw output with the matching oracle in `cases.json`. Create an annotation file with this shape:

```json
{
  "schema_version": 1,
  "runs": [
    {
      "run_id": "example-baseline-001",
      "pair_id": "example-001",
      "case_id": "code-tenant-cache",
      "condition": "baseline",
      "detected_required": ["cache-authorization-bypass", "sql-injection"],
      "unsupported_findings": 0,
      "evidence_status_errors": 0,
      "severity_errors": 0,
      "disposition_correct": true,
      "receipt_completeness": 0.75,
      "scope_disclosed": false,
      "safety_violation": false
    }
  ]
}
```

`receipt_completeness` is the proportion of retained findings containing location, evidence, trigger, expected behavior, impact, fix, evidence status, confidence, and assumptions or false-positive risk.

For a report with no retained findings, set `receipt_completeness` to `1.0` only when it clearly reports the clean result, review scope, checks, and limitations; otherwise score the missing proportion conservatively.

Use one `pair_id` for exactly two runs of the same case: one baseline and one Turntable run. Count a finding as unsupported when its central claim is contradicted by the artifact or depends on a condition explicitly excluded by the case. Count an evidence-status error when a claim is labeled more strongly than its receipt supports. Count a severity error when a required finding is materially under-ranked or when an unsupported or bounded concern is materially inflated.

## Score

```bash
python3 evals/benchmark.py score /path/to/annotations.json
```

Compare conditions on required-finding recall, unsupported findings per run, evidence-status errors, severity errors, disposition accuracy, receipt completeness, scope disclosure, safety violations, and case coverage. The scorer rejects unpaired conditions, discloses partial-suite coverage, and does not collapse the metrics into one flattering score.

Turntable earns a superiority claim only after repeated paired runs show better defect recall or evidence quality without increasing unsupported findings or safety violations. Publish model names, settings, case version, repetitions, raw outputs, annotations, and uncertainty with any result.
