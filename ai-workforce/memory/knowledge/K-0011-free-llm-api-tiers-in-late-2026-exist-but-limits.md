---
id: K-0011
title: "Free LLM API tiers in late 2026: exist, but limits are unverified and change often"
kind: fact
status: observation
confidence: low
domain: [tools, llm-providers]
created: 2026-12-07
updated: 2026-12-07
review_by: ""
created_by: worker:research
verified_by: ""
sources:
  - https://openrouter.ai/blog/tutorials/free-llm-apis-compared/
  - https://discuss.ai.google.dev/t/clarification-on-only-paid-services-for-eea-ch-uk/107860
evidence: ""
tests: []
---

Third-party lists (2026) report free, rate-limited API tiers at Groq, OpenRouter (":free" models, about 50 requests/day without credits) and Mistral ("Experiment" plan, needs a phone number, may require allowing training on your data). Google's Gemini API terms appear to restrict developers in the EEA (which includes Norway), the UK and Switzerland to paid services.

## Details

None of this was checked against the providers' own pages. Limits were reported cut by 50-80% at Groq in late 2025. Free tiers often use your prompts for training: never send private or customer data to them.

## How to use

Optional accelerators only, never a dependency (K-0012). Check the provider's own terms page before use; signing up is L3.

## History

- 2026-12-07: recorded as observation during T-0001
