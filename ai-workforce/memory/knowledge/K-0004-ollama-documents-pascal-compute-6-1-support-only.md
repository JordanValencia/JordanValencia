---
id: K-0004
title: Ollama documents Pascal (compute 6.1) support only with driver 570 or newer
kind: fact
status: hypothesis
confidence: medium
domain: [hardware, llm-engines]
created: 2026-12-07
updated: 2026-12-07
review_by: ""
created_by: worker:research
verified_by: ""
sources:
  - https://docs.ollama.com/gpu
  - https://aur.archlinux.org/packages/ollama-cuda12-bin
evidence: ""
tests: []
---

Ollama's GPU documentation reportedly lists NVIDIA compute capability 5.0+ as supported, with cards of compute 5.0-6.2 (which includes the GTX 1070) needing driver 570 or newer. Community reports say Pascal users may need Ollama's CUDA 12 build rather than a CUDA 13 build.

## Details

Only a search-result excerpt of the official docs was seen, and an older cached copy of the same page listed a different minimum driver, so the requirement has changed over time. Kept as a hypothesis until someone runs Ollama on the PC.

## How to use

Ollama is a candidate engine, not a decision. The deciding test is a benchmark on the actual GTX 1070s (see T-0004).

## History

- 2026-12-07: recorded as hypothesis during T-0001
