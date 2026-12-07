---
id: T-0001
title: Build the V0.1 foundation from the project handover
status: done
worker: big-brain
permission: L2
approved_by: ""
priority: 1
milestone: M0
domains: [core, tools, hardware]
created: 2026-12-07
updated: 2026-12-07
time_spent_min: 0
cost_nok: 0
revenue_nok: 0
knowledge_out:
  - K-0001
  - K-0002
  - K-0003
  - K-0004
  - K-0005
  - K-0011
  - K-0012
  - K-0013
  - K-0014
  - K-0015
---

## Goal

Turn the project handover (4 December 2026) into working project artifacts: a
minimum viable architecture, portable memory and task formats, operating and
permission rules, a first learning-capable worker, a first business experiment
and measurable milestones. Not another theoretical roadmap.

## Success criteria

- [x] Formats defined and enforced by a validator that passes.
- [x] Rules and permission levels written, with an emergency stop.
- [x] One worker defined with workflows that implement the learning loop.
- [x] A tool that turns any task into a prompt for *any* model and records the
      reply, without any paid service or installed library.
- [x] Hardware and free-tool claims checked against sources; facts and hypotheses
      separated.
- [x] A first business experiment with a validation plan and kill criteria.
- [x] Milestones that can be checked, not just described.
- [x] No personal or financial details in the repository (it is public).

## Constraints

0 NOK budget. The repository is public, so personal details stay out. The owner was
away during the work, so no owner decisions could be made; they are listed as open
questions and L3 tasks instead.

## Plan

1. Check the repository (found: public GitHub profile repository, so work goes in
   the `ai-workforce/` folder on a branch, and personal data stays out).
2. Verify the hardware and tool facts the design depends on.
3. Write formats, rules, worker, workflows, then the tool, then the docs.
4. Run a first real research task (T-0002) through the workflow.
5. Validate, test, commit, push.

## Log

- 2026-12-07 Repository is public (profile README repo). Decided: everything under
  `ai-workforce/`, no personal data, recommend moving to a private repository (T-0006).
- 2026-12-07 Verification changed the design: GitHub Models (planned as a free
  cloud model reachable from GitHub Actions) was retired on 2026-07-30 (K-0001).
  Dropped it; the design now needs no free cloud API at all (ADR-005).
- 2026-12-07 Verified the motherboard's lane layout: 3 GPUs run x8/x8/x4-Gen2, and a
  future NVMe must use M2_1 or the third GPU slot is lost (K-0002).
- 2026-12-07 Verified Windows 10 security updates continue to 2027-10-12 if enrolled
  (K-0005), so no OS change is forced now.
- 2026-12-07 Built `tools/aiw.py` (validate, status, new, pack, ingest, run, promote)
  with tests, including a mock model server.

## Result

The `ai-workforce/` folder: see `README.md` for the map and `docs/ARCHITECTURE.md`
for the design and its reasoning.

## Verification

- `python tools/aiw.py validate` passes (warnings only for entries checked by the
  same session that created them).
- `python -m unittest discover -s tools` passes, including an end-to-end
  `aiw run` against a local mock OpenAI-compatible server.
- Not verified: the tool against a real model; `tools/inventory.ps1` on Windows
  (no Windows machine available). Both are explicit next tasks (T-0003, T-0007).

## Lessons

- Verifying "known" facts before designing around them paid off immediately
  (K-0012). The rule stays: verify first.
- Several official hosts were blocked from the research environment; facts that
  rest on search excerpts are marked medium confidence (K-0015).
