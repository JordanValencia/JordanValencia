# Permissions

> **owner-only.** Only the owner may change this file. Version 0.1, 2026-12-07.

Every task declares the level it needs (`permission:` in the task file). Every
worker declares the highest level it may work at (`max_permission:`). `aiw run`
refuses a task whose level is above the worker's, and refuses any L3 task without
`approved_by: owner`.

## Levels

| Level | Name | Allowed | Examples |
|---|---|---|---|
| **L0** | Read | Read the repository; research public sources; draft text inside the task or `runs/` | Answer a research question; draft a report |
| **L1** | Normal | L0, plus: create and update tasks; record observations; write drafts; on the PC, monitor hardware, start/stop the system's own processes, choose which GPU runs which job | Log a run; capture a lesson; move a model between GPUs |
| **L2** | Advanced | L1, plus: install software from the approved list; change configuration; run benchmarks; promote knowledge with evidence; publish a new workflow version. **Every L2 change records its undo step first.** | Install llama.cpp; change a model's context size; mark a procedure `tested` |
| **L3** | Owner approval | Only with `approved_by: owner` in the task | See the list below |

## Always L3 (owner approval)

**Money:** any spending, subscriptions, free trials that need a card, purchases,
payment accounts, API keys tied to billing, loans or credit.

**People:** contacting anyone, posting publicly, replying to customers, publishing
anything, acting or signing in the owner's name, creating accounts.

**Obligations:** tax, reporting to public authorities, business registration,
contracts, terms of service acceptance, anything legal.

**Hardware:** firmware or BIOS changes, overclocking, voltage or power-limit
increases, fan curve changes that reduce cooling, moving hardware.

**Data:** deleting or formatting anything outside the project's own scratch folders,
repartitioning, changing backups.

**Security:** firewall, remote access, credentials, user accounts, disabling updates
or antivirus, opening ports.

**Rules:** any change to `rules/`, to the STOP mechanism, or to what a worker's
`max_permission` is.

## Approved software list (for L2 installs)

Empty in V0.1. Candidates, each to be approved by the owner in a task after research:

- llama.cpp (CUDA 12 build for Windows; see `docs/HARDWARE.md`)
- Python 3 (for `tools/aiw.py`)
- Git for Windows
- NVIDIA driver from the R580 branch (the last branch that supports the GTX 1070;
  see K-0003)

## Notes on V0.1 reality

- In V0.1, workers produce **text only**. A model called by `aiw run` cannot take any
  action outside the repository; the owner performs every external action. That is
  the strongest safety property the system has today. Any future tool access must be
  added one tool at a time, each with its own permission level.
- The permission check is enforced by `aiw run` and `aiw validate`. A human or model
  editing files directly can bypass it; review catches that in V0.1. See
  `docs/ARCHITECTURE.md`, known limitations.
