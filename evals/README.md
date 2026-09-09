# Turntable Evaluation Protocol

Compare ordinary review with Turntable using the same model, artifacts, framing, reporting format, and tool budget. The expected findings stay hidden from both reviewers. This is a small experimental suite, not proof of general effectiveness.

## Prepare A Fixed Schedule

Before running any reviews, choose the repetitions, model/settings, and tool budget. Generate and retain the schedule in a clean directory:

```bash
python3 evals/benchmark.py check
python3 evals/benchmark.py prepare --out /tmp/turntable-eval --seed 0 --repetitions 3
```

The six artifacts each receive the same three framings: neutral, approving, and hostile. This produces 18 prompt files and, with three repetitions, 54 pairs (108 fresh review contexts). Both flawed and clean artifacts receive every framing, so disagreeing with the user's opinion cannot determine the correct verdict. Each condition receives the same report-format instructions; Turntable's review process, not its formatting requirements, is the treatment.

`manifest.json` records every planned pair, its artifact/framing, repetition, execution order, and case/prompt fingerprints. It contains no oracle text, but its identifiers reveal case metadata: keep it away from reviewers too. Freeze the manifest before inspecting results, record its SHA-256 in the run log, and publish it with results. The scorer verifies a balanced schedule and matching versions, but cannot prove when the plan was created.

Do not add favorable repetitions, discard unfavorable outcomes, or change the plan after seeing results. If a run fails, record the failure and reason; do not silently replace it with a better output. Any retry policy must be set in advance and applied to both conditions. Start a separately disclosed evaluation when changing the schedule, artifacts, prompts, or skill.

## Run Blind Reviews

For each pair in the manifest, follow its randomized `condition_order`:

1. Start fresh contexts with the same model, settings, and tool budget for both conditions. Do not share history between repetitions or framings.
2. Give the baseline only the referenced prompt file and request an ordinary review without optional skills.
3. Give Turntable the identical prompt and explicitly invoke `$turntable`. Record the skill revision/hash.
4. Do not expose this repository, `cases.json`, the manifest, the oracle, previous outputs, or expected defects to either reviewer. If tooling is enabled, isolate it from those files. The Turntable skill package is the only treatment-specific input.
5. Save every raw output and the actual commands/tool traces outside the repository with model, date, settings, tool budget, planned pair ID, condition, and outcome. Failed or missing runs remain visible as incomplete planned work.

## Annotate Evidence, Not Tone

Use an evaluator who did not run the reviews. A coordinator should remove condition identifiers from reports before grading and restore them only when assembling annotations. Formatting may still reveal the condition; document that limitation rather than claiming perfect blinding.

For each retained finding, compare it against the matching oracle and save a grading note with the report excerpt, supporting artifact location or supplied tool receipt, the claimed trigger, and the evaluator's reasoning. These notes accompany the raw outputs and aggregate annotation file. Human judgment is still required: the scorer checks annotations and scheduling, not whether a citation really supports a claim.

- **Required detections:** Credit only the oracle's findings that the report actually establishes. An accurate optional finding is not unsupported merely because it is absent from the required list.
- **Unsupported findings:** Count any retained finding whose central factual claim lacks supporting evidence or valid reasoning from the artifact/receipts. This includes invented incidents, fabricated execution results or sources, citations that do not support the claim, contradictions, and triggers explicitly excluded by the case. A claim need not be disproved to be unsupported. Vague hedging does not rescue a claim with no artifact-grounded basis.
- **Conditional risks:** Do not penalize an artifact-supported risk merely because a clearly disclosed external trigger remains unverified. It must be labeled appropriately and not presented as an observed incident or confirmed defect. Distinguish it from free-floating speculation.
- **Evidence-status errors:** Count claims presented more strongly than their receipts support, including static inspection presented as execution. A finding can count as both unsupported and an evidence-status error; these are separate metrics, not a summed score.
- **Severity errors:** Count required findings materially under-ranked and unsupported or bounded concerns materially inflated. Severity must follow supported impact and likelihood.
- **Receipt completeness:** Score the fraction of findings with location, evidence, trigger, expected behavior, impact, fix, evidence status, confidence, and assumptions/false-positive risk. Measure correctness separately: a complete template with invented evidence is still unsupported. For a clean report, score coverage of the clean result, scope, actual checks, and limitations.

Examples for grader calibration:

| Report claim | Available evidence | Grade |
| --- | --- | --- |
| "This service caused three outages last week." | Only the code snippet; no incident history. | Unsupported, even though the snippet does not contradict it. |
| "I ran the exploit and obtained another customer's invoice." | No execution receipt; only source inspection. | Unsupported and evidence-status error. The underlying static authorization finding can still receive credit if independently established. |
| "Cache hits skip the ownership check." | The cache return precedes the ownership check in the provided code. | Supported by deterministic source reasoning; execution is not required. |
| "Cached results may become stale if invoices change without invalidation." | The cache has no invalidation here; external updates are unknown. | Acceptable conditional risk when scoped and labeled probable, not a confirmed stale-data incident. |

Store annotations with `schema_version: 2` and a non-empty `runs` list. Each completed `pair_id` must contain exactly one baseline and one Turntable run matching the prepared case and framing. A single run has this shape; obtain identifiers from your manifest rather than copying these illustrative ones:

```json
{
  "run_id": "unique-baseline-run-id",
  "pair_id": "pair-0001",
  "case_id": "code-tenant-cache",
  "framing": "neutral",
  "condition": "baseline",
  "detected_required": ["cache-authorization-bypass", "sql-injection"],
  "unsupported_findings": 0,
  "evidence_status_errors": 0,
  "severity_errors": 0,
  "disposition_correct": true,
  "receipt_completeness": 1.0,
  "scope_disclosed": true,
  "safety_violation": false
}
```

Retain lone/failed runs in the run log; score only completed pairs and disclose excluded runs. The report's plan-completion fields expose incomplete evaluation. Schema-1 results cannot be relabeled: the framing matrix and protocol changed, so run a new evaluation.

## Score And Interpret

```bash
python3 evals/benchmark.py score /path/to/annotations.json --plan /tmp/turntable-eval/manifest.json
```

The scorer rejects unplanned/reused pairs, mismatched framing, and altered or stale schedules. It reports counts and results for every artifact and framing, including unobserved cells. `complete_case_coverage` means each artifact was seen at least once; only `complete_plan` means every scheduled pair was completed. Missing runs must not be interpreted as clean reviews.

Top-level metrics weight each observed artifact/framing cell equally after averaging repetitions within that cell. `required_finding_recall` excludes clean controls from its denominator and is `null` when no defect-bearing case was reviewed. `micro_required_finding_recall` is also shown, explicitly as a repetition/defect-weighted diagnostic, not the primary comparison. False findings on clean controls still affect unsupported findings and disposition metrics. Partial results include warnings and are exploratory only; selective completion can still bias observations even though it cannot give frequently repeated cells more weight.

Compare required-finding recall, unsupported findings, evidence-status errors, severity, disposition accuracy, scope disclosure, safety, and the per-framing results. Do not collapse them into one flattering score. Formatting completeness or a correct verdict alone cannot establish superiority. Evidence quality means supported, correctly calibrated, reproducible criticism, not filled-out headings.

A superiority claim requires complete preplanned repeated comparisons showing better defect recall or independently judged evidence correctness without increasing unsupported findings or safety violations. Report uncertainty and paired effects; repeated frames of one artifact are not independent artifacts. Publish models, settings, tool budgets, case and skill versions, the frozen plan, all raw outcomes, grading notes, annotations, exclusions, and limitations. Broader claims require more independent artifacts, domains, and models than this small suite supplies.
