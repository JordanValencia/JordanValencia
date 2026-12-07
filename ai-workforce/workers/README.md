# Workers

A worker is a **role definition**, not a separate program or model. In V0.1 a worker
is one file that says what the role produces, what it may do (`max_permission`),
which workflows it follows and when it must escalate. Any model can play any worker;
`aiw pack` combines the worker, its workflows, the relevant knowledge and the task
into one prompt.

This is deliberate (see ADR-003 in `docs/DECISIONS.md`): with one model available,
separate "worker processes" would add complexity and no capability. Specialisation
comes from the accumulated workflows and knowledge, which survive any model change.
Separate processes, separate GPUs and smaller specialised models come later, when a
worker has a proven workflow and enough volume to justify them.

| Worker | File | Max level | Status |
|---|---|---|---|
| Research | `research.md` | L1 | active (first learning-capable worker) |
| Business opportunity | - | - | planned: after the first experiment has data |
| Development | - | - | planned: when code tasks become frequent |
| Quality assurance | - | - | planned: needed to verify other workers' output independently |
| Financial analysis | - | - | planned: needs the private overlay |
| Hardware optimisation | - | - | planned: after the PC is online (Phase 4) |
| Execution | - | - | planned: only after tool access is designed (Phase 2+) |

## Adding a worker

1. Copy `research.md`, change `id`, `name`, `max_permission`, `workflows`, `domains`.
2. Write the body: what it produces, may, may not, when it escalates, how it improves.
3. Set `max_permission` as low as possible. Raising it is an L3 change.
4. Run `python tools/aiw.py validate`.
