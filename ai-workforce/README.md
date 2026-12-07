# AI Workforce

An owner-controlled system of AI workers that research, build and run small business
processes. It starts with free tools and an iPhone and moves to the owner's own PC,
without depending on any single AI model. Version 0.1, Phase 0 (Foundation).

**Current state: [`STATUS.md`](STATUS.md)** · Vision: [`docs/VISION.md`](docs/VISION.md) ·
Design: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) · Next decisions:
[`docs/OPEN_QUESTIONS.md`](docs/OPEN_QUESTIONS.md)

## What exists now (V0.1)

- **Memory with explicit trust levels**: `memory/knowledge/`. Every entry is marked
  observation, hypothesis or verified (tested and proven for procedures), with
  sources and a re-check date. 15 entries so far, from verified research on the
  hardware, free tools and the first business idea.
- **Tasks**: `tasks/`, one file each, following the learning loop.
- **Rules and permissions**: `rules/`, owner-only, with an emergency stop.
- **The first learning-capable worker**: `workers/research.md` plus the workflows in
  `workflows/` (learning loop, verified research).
- **A first business experiment**: `business/EXP-001-...md`, with a validation plan
  and kill criteria decided in advance.
- **`tools/aiw.py`**: one file, standard-library Python. Turns any task into a prompt
  for any model, records the reply, captures lessons as unverified observations,
  enforces permissions and the stop switch, and validates everything. 20 tests.
- **`tools/inventory.ps1`**: read-only PC inventory for Windows (not yet tested).

What does **not** exist yet: scheduling, autonomy, phone notifications, local
models. See `docs/ARCHITECTURE.md`, section 8.

## How to use it

**From the iPhone (free):**
- Read anything in the GitHub app or Safari. `STATUS.md` is the dashboard.
- Create or edit a task on github.com (Add file -> Create new file, copy
  `templates/task.md`), then commit.
- Approve an L3 task: edit it and set `approved_by: owner`.
- **Emergency stop:** create a file named `STOP` in this folder. Delete it to resume.
- Run a worker with a free chat app: copy a pack from `packs/`, paste it in, then
  paste the reply into the task's Log.

**With any computer that has Python 3** (cloud session or the PC):

```
cd ai-workforce
python tools/aiw.py status --write         # dashboard -> STATUS.md
python tools/aiw.py validate               # check every file
python tools/aiw.py new task "Verify X" --worker research --domain hardware
python tools/aiw.py pack T-0007 --out pack.txt     # prompt for ANY model
python tools/aiw.py ingest T-0007 reply.md         # record the reply
python tools/aiw.py promote K-0004 verified --by owner --source <url> --review-by 2027-06-01
python -m unittest discover -s tools       # run the tests
```

**With a model server** (a local llama.cpp server on the PC, or any
OpenAI-compatible provider):

```
set AIW_BASE_URL=http://127.0.0.1:8080/v1      (PowerShell: $env:AIW_BASE_URL="...")
set AIW_MODEL=local
python tools/aiw.py run T-0007
```

**Starting a session with a new model:** paste `BOOTSTRAP.md` first.

## When the owner is home with the PC

1. **T-0003**: run `tools/inventory.ps1` (read-only) and read the PSU label.
2. **T-0006**: decide whether the project moves to a private repository (recommended).
3. **T-0007**: pick two car models for the sample reports.

The GPU work (T-0004) starts after these, and after llama.cpp is approved for
installation.

## Map

```
BOOTSTRAP.md           paste into any model to start a session
STATUS.md              generated dashboard
docs/                  vision, architecture, decisions, milestones, hardware, tools, open questions
rules/                 owner-only: operating rules, permissions
memory/FORMAT.md       knowledge format and trust ladder
memory/knowledge/      K-0001 ... one fact, lesson or procedure per file
tasks/FORMAT.md        task format and lifecycle
tasks/                 T-0001 ...
workers/               role definitions (research)
workflows/             versioned procedures (WF-0001 learning loop, WF-0002 verified research)
business/              experiments, scoring rubric, ledger template
templates/             blank task and knowledge files
packs/                 pre-built prompts for phone use
runs/                  every model reply, unchanged (task history)
tools/                 aiw.py, tests, inventory.ps1
```
