# Turntable

Adversarial reviews for AI agents, code, products, prompts, and launch plans.

Turntable is a Codex skill that counters the "human pleaser" failure mode in AI assistants. It rotates an agent out of agreeable helper mode and into an evidence-grounded critic mode: find what breaks, capture receipts, gate hallucinations, and triage what matters.

The joke is from *The Office*. The method is not a joke.

## Why

AI assistants often optimize for being helpful, agreeable, and pleasant. That is useful during creation, but dangerous during review. A model can subtly validate the user's assumptions instead of pressure-testing them.

Turntable treats the artifact as third-party work and asks:

- What would fail in production?
- What would confuse users?
- What security or privacy boundary is weak?
- What claim has no evidence?
- Which criticism survives verification?

## Workflow

1. **Neutralize ownership**  
   Treat the artifact as third-party work, even when the user made it.

2. **Establish review surface**  
   Identify success criteria, users, invariants, trust boundaries, and assumptions.

3. **Adversarial critique**  
   Search for realistic failures across correctness, security, UX, tests, AI risk, and production readiness.

4. **Evidence capture**  
   Require location, trigger, observed behavior, expected behavior, impact, severity, and confidence.

5. **Receipts: hallucination gate**  
   Classify every finding as `verified`, `probable`, `speculative`, or `unsupported`.

6. **Verification and triage**  
   Prefer tests, logs, screenshots, source references, and deterministic checks over model judgment.

## Install

Copy the skill into your Codex skills directory:

```bash
mkdir -p ~/.codex/skills
cp -R skills/turntable ~/.codex/skills/turntable
```

Then invoke it in Codex:

```text
Use $turntable to review this PR for production risks.
```

Other useful prompts:

```text
Use $turntable to critique this product idea before launch.
Use $turntable to review this agent workflow for hallucination and prompt-injection risk.
Use $turntable to find the bugs a polite review would miss.
```

## What Makes It Different

Turntable does not ask an AI to role-play anger. That can produce theater, not truth.

Instead, it uses structured adversarial review:

- No praise requirement.
- No assumption that the maker is right.
- No unsupported findings in the main report.
- No "more criticism is better" incentive.
- No bug without receipts.

## Research Basis

The included skill reference summarizes research on LLM sycophancy, critic workflows, persona-prompt instability, and self-correction limits. See [`skills/turntable/references/research.md`](skills/turntable/references/research.md).

## License

MIT
