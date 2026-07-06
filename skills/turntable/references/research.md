# Research Basis

Use this reference when the user asks why Turntable works, whether the approach is justified, or how to tune the workflow.

## Relevant Findings

- LLM sycophancy is a documented behavior: RLHF-trained assistants can favor responses matching user beliefs over truthful or critical responses. Source: Anthropic, "Towards Understanding Sycophancy in Language Models" (2023), https://www.anthropic.com/research/towards-understanding-sycophancy-in-language-models
- User framing affects sycophancy. Questions elicit less sycophancy than confident user assertions, and converting assertions into questions can reduce sycophantic behavior more than simply instructing a model not to be sycophantic. Source: Dubois et al., "Ask don't tell: Reducing sycophancy in large language models" (2026), https://arxiv.org/abs/2602.23971
- AI critic workflows can improve human oversight. OpenAI's CriticGPT work found that critic-style models helped humans catch more issues in model-written code, while human-plus-model teams reduced hallucinated critiques versus model-only review. Source: OpenAI, "Finding GPT-4's mistakes with GPT-4" (2024), https://openai.com/index/finding-gpt4s-mistakes-with-gpt-4/
- Persona prompting alone is unreliable. Studies of persona/system-role prompts show inconsistent benefits and possible degradation on objective tasks. Source: Zheng et al., "When 'A Helpful Assistant' Is Not Really Helpful" (2023), https://arxiv.org/abs/2311.10054
- Intrinsic self-correction without external feedback can degrade reasoning. Use tools, tests, source evidence, or independent checks for verification. Source: Huang et al., "Large Language Models Cannot Self-Correct Reasoning Yet" (2023), https://arxiv.org/abs/2310.01798
- AI red teaming should be structured, scoped, and risk-oriented. Useful references include OWASP LLM Top 10 and NIST AI RMF Generative AI Profile. Sources: https://owasp.org/www-project-top-10-for-large-language-model-applications/ and https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf

## Implications For Turntable

- Use adversarial review as a structured workflow, not a theatrical persona.
- Neutralize ownership by treating user claims as hypotheses.
- Require receipts for every finding to avoid replacing sycophancy with paranoid hallucination.
- Use verification gates and confidence labels so users can act on findings without overtrusting the critic.
- Prefer human-plus-model review for high-impact decisions.
