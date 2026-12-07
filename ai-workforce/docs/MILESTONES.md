# Milestones

Each milestone has checkable criteria. "Done" means every box is ticked with
evidence (a task, a run, a measurement), not a feeling of progress.

| | Milestone | Phase | State |
|---|---|---|---|
| M0 | Foundation | 0 | **Done 2026-12-07**, except owner confirmation of the project location (T-0006) |
| M1 | First learning loop closed, on a different model | 1 | Not started (T-0007) |
| M2 | PC online with a local model | 4 (pulled forward) | Not started (T-0003, T-0004) |
| M3 | Real demand signal | 3 | Not started (T-0005, EXP-001 steps 2-5) |
| M4 | First 100 NOK of genuine revenue | 3 | Not started |
| M5 | Repeatable | 3-5 | Not started |
| M6 | Unattended operation | 5 | Not started |

M2 and M3 run in parallel: one is the owner's evening at the PC, the other is
research and conversations. Neither waits for the other.

## M0: Foundation

- [x] Formats for knowledge, tasks, workers and workflows, enforced by `aiw validate`
- [x] Operating rules and permission levels, including an emergency stop
- [x] One worker (Research) with the learning loop and a research workflow
- [x] Tool that packs a task for any model and records the reply (`tools/aiw.py`), with tests
- [x] Hardware and tool facts verified with sources, trust level stated
- [x] First business experiment designed, with kill criteria
- [ ] Owner has chosen where the project lives (T-0006)

## M1: First learning loop closed, on a different model

Proves model independence and the learning loop.

- [ ] A task (T-0007) run by a model *other than the one that built V0.1*, from a pack
- [ ] Reply recorded in `runs/`; at least one LESSON captured as an observation
- [ ] Owner reviewed the result; corrections recorded
- [ ] At least one lesson promoted with evidence, and WF-0002 released as v0.2 with it
- [ ] The next similar task uses v0.2 and its result is compared with v0.1 (time, corrections)

## M2: PC online with a local model

- [ ] Inventory confirmed, including PSU wattage (T-0003)
- [ ] llama.cpp (or the engine T-0004 picks) approved and installed, with the undo recorded
- [ ] Benchmark table: 1 vs 2 vs 3 GPUs, tokens/s, VRAM, power, temperature (T-0004)
- [ ] `aiw run` completes a real task against the local endpoint
- [ ] Local answer compared with a cloud answer on the same task; the gap recorded

## M3: Real demand signal

- [ ] Reporting rules answered from official sources and read by the owner (T-0005)
- [ ] Two sample reports reviewed by the owner (T-0007)
- [ ] 5+ real people (not AI, not invented) have seen a sample and answered the three questions
- [ ] 5 free reports delivered with feedback, or the channel judged and changed per EXP-001's rules

## M4: First 100 NOK of genuine revenue

- [ ] A real customer paid at least 100 NOK in total for AI-assisted work
- [ ] Recorded in the ledger and reported according to T-0005
- [ ] Time and cost of the order recorded, so profit per hour is known

## M5: Repeatable

- [ ] 5+ paid orders
- [ ] Median owner time per order measured and trending down
- [ ] Research procedure for reports at `proven` (3+ recorded successful uses)
- [ ] At least one manual step replaced by a script
- [ ] Customer rating 4/5 or better on average

## M6: Unattended operation

- [ ] A scheduled job on the PC runs a worker daily for 7 days without supervision
- [ ] A daily report reaches the phone
- [ ] STOP tested: it halts the scheduled job
- [ ] Rules, STOP and backups protected from the automated worker's write access (`ARCHITECTURE.md`, limitation 2)
- [ ] Recovery tested: a bad change rolled back from git
