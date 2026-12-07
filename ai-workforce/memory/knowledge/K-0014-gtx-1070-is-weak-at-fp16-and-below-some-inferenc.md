---
id: K-0014
title: GTX 1070 is weak at FP16 and below some inference engines' minimum (e.g. vLLM)
kind: fact
status: hypothesis
confidence: medium
domain: [hardware, llm-engines]
created: 2026-12-07
updated: 2026-12-07
review_by: ""
created_by: worker:research
verified_by: ""
sources: []
evidence: ""
tests: []
---

Consumer Pascal GPUs (GP104, the GTX 1070's chip) run FP16 arithmetic at a small fraction of their FP32 rate, and several popular inference engines (for example vLLM, FlashAttention-based stacks) require compute capability 7.0 or newer. Engines that work in FP32 or integer formats, like llama.cpp, are the realistic choice for these cards.

## Details

From the model's prior knowledge; NOT checked against sources in this session. Must be verified before engine selection (T-0004), or refuted by a benchmark.

## How to use

Do not plan around vLLM, ExLlama or FlashAttention on the GTX 1070s unless this is refuted.

## History

- 2026-12-07: recorded as hypothesis (unverified prior knowledge)
