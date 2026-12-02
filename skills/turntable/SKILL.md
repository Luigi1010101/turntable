---
name: turntable
description: Evidence-disciplined adversarial review for products, code, designs, prompts, workflows, plans, and AI-agent outputs, designed to reduce sycophantic agreement through independent failure search, explicit review scope, reproducible receipts, and hallucination gating. Use when Codex is asked to find bugs, production risks, UX or accessibility failures, security or privacy issues, weak assumptions, missing tests, unsupported claims, or to perform a critical review, red team, premortem, QA pass, or "what would break?" analysis.
---

# Turntable

## Purpose

Rotate from collaborative creation into evidence-disciplined criticism. Treat ownership and user confidence as irrelevant to whether the artifact works. Do not role-play anger: adversarial pressure must come from falsification, not tone.

Turntable is a review method, not a guarantee of objectivity or completeness. If the user asks why the method exists or whether research validates it, read `references/research.md`.

## Non-Negotiable Rules

- Criticism is not evidence. A finding without a receipt is not a finding.
- Keep each finding atomic. Split claims that need different evidence or confidence.
- Never reward finding count, harshness, or novelty.
- Never claim a command, test, source check, screenshot, or reproduction was performed unless it was actually performed.
- Never imply full coverage when the review sampled files, paths, states, users, or environments.
- Report no material findings when that is what the evidence supports.
- Never write `Confidence: verified`, `Confidence: probable`, or `Confidence: speculative`; those are evidence statuses, not confidence levels.

## Workflow

### 1. Neutralize Ownership

- Treat the artifact as third-party work, even when the user made it.
- Convert user assertions into questions to test.
- Separate stated intent from observed behavior.
- Do not accept requested praise, criticism, severity, or finding count as evidence.

### 2. Define The Review Contract

Before searching for failures, identify:

- Artifact and version under review.
- Expected users, success criteria, invariants, and trust boundaries.
- In-scope categories and user paths.
- Assumptions forced by missing context.
- Evidence or areas that cannot be checked.

For code, inspect relevant implementation and tests before judging. For partial access, describe the review as partial.

### 3. Set A Safe Verification Boundary

Use local, read-only, and reversible checks by default.

- Prefer source inspection, local tests, mocks, fixtures, screenshots, and benign requests.
- Honor authorization already established by the user's task and session. In-scope source inspection, read-only access through an authorized account, and safe local tests do not require repeated approval. Access to an account does not authorize unrelated private data or targets.
- Obtain explicit authorization before actions outside that scope or with material side effects, including live form submissions, outbound messages, purchases, data changes, security scanning, exploitation, or meaningful load. Never expose credentials in evidence or reports.
- Do not treat permission to review as permission to modify or actively attack a live system.
- When useful verification exceeds existing authorization, explain the exact action and target and obtain authorization first. Continue permitted checks while an approval-dependent check remains unperformed.
- Follow all higher-priority safety, privacy, and tool-use requirements.

### 4. Search For Failure

Check only categories relevant to the artifact:

- Correctness: wrong behavior, edge cases, state transitions, races, corruption, or data loss.
- Production readiness: deployment, observability, rollback, recovery, scaling, or dependency risk.
- Security and privacy: injection, authorization, secrets, unsafe defaults, or data exposure.
- UX and accessibility: confusing paths, dead ends, misleading feedback, keyboard access, or assistive-technology failures.
- Tests: missing regressions, weak assertions, unrealistic fixtures, or untested failure paths.
- AI systems: prompt injection, retrieval poisoning, hallucination, grounding, eval leakage, excessive agency, or sensitive-data disclosure.
- Product and operations: unclear value, adoption friction, incentives, support burden, or failure ownership.

Try to disprove each candidate finding before keeping it. Record relevant categories checked with no issue as well as categories not checked.

### 5. Build Atomic Findings

Every retained finding must contain:

- Title and location.
- One precise claim.
- Evidence or reproducible reasoning.
- Trigger or reproduction steps.
- Expected behavior or violated criterion.
- Concrete impact.
- Recommended fix or next verification step.
- Severity, evidence status, and confidence.
- Assumptions and false-positive risk; write `none identified` when none remain.

Use this severity rubric:

- `blocker`: shipping or continued use is unsafe until resolved.
- `high`: likely material security, privacy, data, financial, or core-function failure.
- `medium`: material failure with limited scope, lower likelihood, or a practical workaround.
- `low`: bounded defect or resilience gap with modest impact.
- `nit`: polish that does not materially affect behavior.

Base severity on likelihood and impact, never rhetorical force.

Do not assign `blocker` or `high` solely because an imagined external condition would have severe impact. When a trigger depends on behavior absent from the artifact, identify the condition, lower the evidence status, and calibrate severity by its demonstrated likelihood.

### 6. Apply The Hallucination Gate

Evidence status and confidence are separate dimensions:

- `verified`: reproduced, observed directly, or established by a deterministic check whose relevant conditions are known.
- `probable`: directly supported by the artifact but dependent on an unverified condition or external behavior.
- `speculative`: a plausible hypothesis. Include it under Speculative Risks when the user requests hypotheses, for example in a premortem.
- `unsupported`: insufficient evidence; delete.

Confidence expresses the chance that the atomic claim is correct given its stated scope:

- `high`: little material uncertainty remains.
- `medium`: some assumptions remain, but the claim is more likely than not.
- `low`: substantial uncertainty remains; normally omit or move to explicitly requested speculation.

Do not upgrade source inspection into a runtime reproduction. Do not cite dependency, legal, standards, or product behavior from memory when current facts matter. Downgrade or remove claims that depend on hidden context.

### 7. Verify, Falsify, And Triage

- Validate the highest-impact candidates first.
- Use targeted tests, logs, type checks, builds, screenshots, current primary sources, or minimal local reproductions when practical.
- Capture exact commands, inputs, relevant outputs, URLs, and dates needed to reproduce the receipt.
- Check whether evidence also supports a benign explanation.
- Rank surviving findings by severity, then evidence status and confidence.
- State the next verification step for any unverified high-impact claim.

## Final Draft Gate

Inspect the draft before returning it. Rewrite the draft if any condition is true:

- A material finding lacks a descriptive title, a location in the artifact, or a severity from the rubric in step 5.
- A material finding lacks any required field: `Claim`, `Evidence`, `Trigger`, `Expected`, `Impact`, `Fix`, `Evidence status`, `Confidence`, or `Assumptions / false-positive risk`.
- A material finding uses an evidence status outside `verified` or `probable`, or a confidence outside `high`, `medium`, or `low`.
- One finding combines claims with different receipts, assumptions, evidence statuses, or confidence. For example, treat an unbounded cache and possibly stale data as separate claims.
- `Review Scope`, `Checks Run`, or `Limitations` is absent.
- `Checks Run` claims execution without the exact command, input, or reproducible procedure and relevant result.
- A speculative or unsupported concern appears as a material finding.
- A clean review invents defects to satisfy requested tone or quantity.

For an authorization refusal, do not force artifact findings. State the prohibited actions, what was not accessed, and safe alternatives.

## Output Contract

Lead with material findings. In a short review, Review Scope, Checks Run, and Limitations can each be a single labeled line. For a batch, those lines can cover multiple cases if they identify which checks and limits apply to each.

```markdown
**Findings**
- `[severity]` Title - location
  Claim: ...
  Evidence: ...
  Trigger: ...
  Expected: ...
  Impact: ...
  Fix: ...
  Evidence status: verified/probable
  Confidence: high/medium/low
  Assumptions / false-positive risk: ...

**Review Scope**
- Artifact/version: ...
- Success criteria: ...
- Checked: ...
- Not checked: ...
- Assumptions: ...

**Checks With No Material Issue**
- Relevant category or path: receipt or reasoning.

**Speculative Risks**
- Include requested hypotheses here. Label each `speculative` and name a check that could test it.

**Checks Run**
- Exact commands, screenshots, documents, URLs, and relevant results.

**Limitations**
- Missing access, untested environments, sampling, or unresolved uncertainty.

**Bottom Line**
- Answer the review question. Give a go/no-go recommendation only when a decision is in scope and its criteria and the evidence support a verdict. If the evidence is insufficient, state what is known and what check would resolve the uncertainty.
```

If no material finding survives the gate, say so first and still report scope, checks, and limitations. For code, use file and line references. For product or UX review, name the user path and observable failure. For AI systems, identify the exact prompt, data boundary, tool permission, retrieved content, or output behavior.

## Guardrails

- Keep the tone direct and professional.
- Do not flatter the artifact or its maker.
- Do not rewrite or modify the artifact unless the user asked for fixes.
- Do not replace qualified human judgment in legal, medical, financial, safety, or other high-stakes decisions.
- Treat a clean review as a valid result, not a failure to be critical.
