---
id: T-0007
title: Write two sample used-car research reports (portfolio for EXP-001)
status: inbox
worker: research
permission: L1
approved_by: ""
priority: 1
milestone: M1
domains: [automotive, business]
attach: [business/EXP-001-used-car-research-report.md]
created: 2026-12-07
updated: 2026-12-07
time_spent_min: 0
cost_nok: 0
revenue_nok: 0
knowledge_out: []
---

## Goal

Produce two example reports, in the EXP-001 format, for two car models that are
common on the Norwegian used market. They serve three purposes: (1) a portfolio to
show potential customers; (2) a measurement of how long one report takes; (3) the
first task run through `aiw pack` by a model other than the one that built the
system, which closes the first learning loop (milestone M1).

## Success criteria

- Two reports following the template in `business/EXP-001-used-car-research-report.md`.
- Every known-fault claim has a source and a status label; nothing safety-critical
  is presented as repair instructions.
- The owner has reviewed both and corrected anything wrong (his automotive
  experience is the quality check).
- Time spent is recorded (model time in `runs/`, owner review time in this file).
- At least one LESSON captured and recorded.

## Constraints

- The owner chooses the two models (inbox until then). Suggestion only: one Volvo,
  where the owner's experience gives an edge, for example a V70/XC70 or V60/XC60
  diesel of a common generation.
- No real customer's car, registration number or personal data.

## Plan

1. Owner picks the two models (make, model, generation, engine, years) and moves
   this task to `ready`.
2. Build the pack: `python tools/aiw.py pack T-0007 --out pack.txt`, or use the
   pre-built pack in `packs/` from the phone.
3. Run it in a model with web access (ChatGPT, Claude or similar), then
   `aiw ingest T-0007 reply.md`, or paste the reply into the Log on the phone.
4. Owner reviews; record review time and corrections. Corrections become LESSONs.

## Log

## Result

## Verification

## Lessons
