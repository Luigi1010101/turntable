# Research Rationale And Limits

Use this reference when the user asks why Turntable exists, whether it is validated, or how to tune it.

## What The Evidence Supports

- Sycophancy is documented in RLHF-trained assistants: responses that match a user's beliefs can be preferred over truthful responses. Source: Anthropic, "Towards Understanding Sycophancy in Language Models" (2023), https://www.anthropic.com/research/towards-understanding-sycophancy-in-language-models
- Input framing affects sycophancy. Converting confident non-questions into questions reduced sycophancy more than a generic instruction not to be sycophantic in the reported experiments. This is a 2026 preprint and should not be treated as settled evidence across all models or tasks. Source: Dubois et al., "Ask don't tell: Reducing sycophancy in large language models," https://arxiv.org/abs/2602.23971
- Human-plus-critic workflows can improve oversight. OpenAI's CriticGPT experiments found more comprehensive critiques and fewer hallucinated bugs for human-plus-model teams than for model-only critique. CriticGPT was specially trained for criticism; this does not prove that a prompt-only skill has the same effect. Source: OpenAI, "Finding GPT-4's mistakes with GPT-4" (2024), https://openai.com/index/finding-gpt4s-mistakes-with-gpt-4/
- Persona prompting alone is unreliable on objective tasks, with effects varying across personas and settings. Source: Zheng et al., "When 'A Helpful Assistant' Is Not Really Helpful" (2023; Findings of EMNLP 2024), https://arxiv.org/abs/2311.10054
- Intrinsic self-correction without external feedback can fail or degrade reasoning in the studied settings. External tests and evidence remain important. Source: Huang et al., "Large Language Models Cannot Self-Correct Reasoning Yet" (2023; ICLR 2024), https://arxiv.org/abs/2310.01798
- OWASP and NIST provide useful AI risk taxonomies, not evidence that Turntable detects those risks reliably. Sources: https://genai.owasp.org/llm-top-10/ and https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf

## What The Evidence Does Not Support

- No cited study evaluates Turntable itself.
- No cited study establishes that adversarial tone, anger, or an enemy persona improves review accuracy.
- No prompt can guarantee independence, complete coverage, or freedom from hallucination.
- Evidence from one model, benchmark, or domain should not be generalized without testing.

## Design Implications

- Convert user assertions into testable questions.
- Use a structured workflow instead of theatrical hostility.
- Require atomic claims, external receipts, and explicit uncertainty.
- Separate evidence status from confidence and severity.
- Compare Turntable against an ordinary-review baseline on hidden-oracle cases.
- Prefer human-plus-model review for consequential decisions.
