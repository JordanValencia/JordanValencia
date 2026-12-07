---
id: T-0004
title: Benchmark local inference on the three GTX 1070s
status: blocked
worker: big-brain
permission: L3
approved_by: ""
priority: 2
milestone: M2
domains: [hardware, llm-engines]
created: 2026-12-07
updated: 2026-12-07
time_spent_min: 0
cost_nok: 0
revenue_nok: 0
knowledge_out: []
---

## Goal

Measure, not assume, what the PC can run: which model sizes fit, how fast they
are on one GPU versus split across three, and what that costs in power.

## Success criteria

A benchmark table in `docs/HARDWARE.md` with, for each configuration: model and
quantisation, GPUs used, prompt speed (tokens/s), generation speed (tokens/s),
VRAM used per GPU, GPU power draw and temperature, and a quality spot-check on one
real task (T-0002's question, answered by the local model, compared with the
cloud answer).

## Constraints

- **Blocked on:** T-0003 (inventory) and the owner approving llama.cpp for the
  approved-software list (installing is L3 until then, see `rules/PERMISSIONS.md`).
- No driver newer than the R580 branch (K-0003). No overclocking or power-limit
  increases. Power-limit *reductions* to save electricity are a later, separate,
  owner-approved experiment.
- Record the undo step before installing anything.

## Plan

1. Re-verify K-0003, K-0004, K-0014 (engine support for sm_61) at the source.
2. Install llama.cpp (Windows, CUDA 12.x build, or Vulkan build as fallback) into
   a folder on the 1 TB HDD; no system-wide changes. Undo: delete the folder.
3. Download two models to the HDD (the 128 GB SSD is too small):
   a ~7-9B model at 4-6 bit (fits one 8 GB card) and a larger model, preferably a
   mixture-of-experts model, that needs two or three cards. Exact models chosen
   at the time from what is current, with their licences checked.
4. Run llama.cpp's own benchmark (`llama-bench`) for: 1 GPU; 2 GPUs; 3 GPUs with
   layer split. Watch `nvidia-smi` for power and temperature.
5. Start `llama-server` and run `aiw run T-xxxx` against it (OpenAI-compatible
   endpoint at `http://127.0.0.1:8080/v1`), proving the model-swap design works.

## Log

## Result

## Verification

## Lessons
