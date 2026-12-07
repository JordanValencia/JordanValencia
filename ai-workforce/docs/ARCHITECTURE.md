# Architecture, V0.1

Status: implemented as described below unless a line says *planned* or
*hypothesis*. Decisions and their reasons are logged in `DECISIONS.md`.

## 1. The idea in one picture

```
                 Owner (iPhone now, PC later)
                 decides, approves L3, reviews
                            |
          +-----------------+------------------+
          |                                    |
    Big Brain (role)                     STATUS.md, tasks,
    best model available:                approvals (GitHub web/app)
    plans, delegates, judges                   |
          |                                    |
    Workers (roles) ---- follow ----> Workflows (versioned procedures)
    research, later QA, finance...            |
          |                                    |
          +---- read / write ----> Repository (the system of record)
                                   knowledge (trust ladder), tasks, runs,
                                   rules (owner-only), decisions
                                               |
                              aiw.py builds a "context pack" for
                              ANY model and records the reply:
                         copy/paste (ChatGPT Free, Claude app ...)
                         or OpenAI-compatible API (local llama.cpp on
                         the GTX 1070s, or any cloud provider)
```

The repository is the brain's long-term memory. Models are interchangeable
processors that read from it and write back to it. That is how the system survives
losing any model, including the one that designed it.

## 2. The seven layers, kept separate

The handover requires these layers to be separable so that any one can be replaced
without rebuilding the others.

| # | Layer | V0.1 (now) | Later (PC, Phase 4+) | What makes it replaceable |
|---|---|---|---|---|
| 1 | Model intelligence | Any chat model via a copy/paste pack, or any OpenAI-compatible endpoint via `aiw run` | Local llama.cpp server on the GTX 1070s for workers; best available model as Big Brain | The pack is plain text; the API is the de facto standard that local servers and most providers speak |
| 2 | Memory and knowledge | `memory/knowledge/K-*.md` with the trust ladder | Same files; a search index when there are hundreds | Plain Markdown in git |
| 3 | Skills and workflows | `workers/*.md`, `workflows/WF-*.md` (versioned) | Plus scripts that replace proven manual steps | Plain Markdown; scripts in Python |
| 4 | Tools and integrations | `tools/aiw.py`. **Workers produce text only; the owner does every external action** | Tool adapters added one at a time, each with a permission level | Each tool is a separate adapter |
| 5 | Scheduling and orchestration | **None.** Work starts when the owner or a session starts it | Windows Task Scheduler (built in) running `aiw` jobs, with the STOP check | `aiw` commands are the unit of work; any scheduler can call them |
| 6 | Hardware management | **None.** Inventory script written (T-0003), untested | Inventory, benchmarks, GPU assignment, temperature and power monitoring | Measurements stored as knowledge; policies as workflows |
| 7 | User interface | GitHub (web on iPhone), chat/Claude Code sessions, `STATUS.md` | Plus push notifications and approvals on the phone (*planned*, tool to be verified) | The UI only reads and writes the same files |

## 3. Big Brain and workers, honestly

In V0.1 there is usually **one model at a time**, and it plays every role. A
"worker" is a role definition: what it produces, what it may do, which workflows it
follows and when it escalates. The value of a worker is not a separate process. It
is the accumulated, versioned procedure and knowledge for one kind of task.

That is also the path to the handover's "compression" idea, in the order that
makes sense:

1. **Written procedure** (workflow v0.1): the model follows steps instead of
   improvising. *Now.*
2. **Refined procedure**: lessons from each run make the steps more specific.
   *Now; the learning loop does this.*
3. **Scripts**: steps that are always the same become code, with no model needed.
   *When a step is proven.*
4. **Smaller model**: once a worker has a proven workflow and enough recorded runs
   (`runs/`), a smaller local model may do it as well as a large one. Tested by
   benchmark, not assumed. *Phase 6.*
5. **Distillation / fine-tuning**: train a small model on the recorded runs of a big
   one. Needs data, an evaluation set and compute. *Phase 6, only if numbers justify
   it.*

Separate processes per worker, and one GPU per worker, become useful when several
workers have real volume at the same time. Not before.

## 4. What works from the iPhone today, and what needs the PC

| Capability | iPhone, today | Needs the PC |
|---|---|---|
| Read all project files, status, decisions | Yes: GitHub app or Safari | |
| Create or edit a task, approve an L3 task | Yes: github.com in Safari (Add file / edit, commit) | |
| Emergency stop | Yes: create a file named `STOP` | |
| Run a worker with ChatGPT Free | Yes, by copy/paste: pre-built pack from `packs/`, paste the reply into the task Log | |
| Run a worker with full tooling (`pack`, `ingest`, `validate`) | Yes, through a Claude Code session on this repository (as this build was done), *if* the owner's plan includes it | |
| Run `aiw.py` on the phone itself | *Unverified*: a free iOS Python app (e.g. a-Shell) might; to be tested | |
| Local models, no per-use cost | | Yes (T-0004) |
| Scheduled, unattended work | | Yes (Phase 5) |
| Phone notifications from the system | | Yes, needs something always on (Phase 5) |

The phone is the control panel. It is never the computer that has to stay awake.

## 5. One task, end to end

```
1. Task file created (tasks/T-0007-...md), status inbox -> ready
2. aiw pack T-0007       -> one prompt: core rules + worker + workflows
                            + trusted knowledge + labelled unverified notes
                            + the task + the required reply format
3. Model answers         -> copy/paste, or `aiw run` (STOP and permission checks first)
4. aiw ingest            -> reply saved unchanged in runs/T-0007/<time>.md
                            FACT:/LESSON: lines -> new K- entries, status observation
                            NEXT: lines -> task "Suggested next"
                            ESCALATE: -> task blocked
                            task -> review
5. Owner / Big Brain     -> check the result against the success criteria
6. aiw promote           -> observations that hold up are promoted, with evidence
7. Workflow new version  -> if a lesson changes how the task should be done
```

The pack has a size limit (`--max-chars`, default 24,000 characters, about 6,000
tokens) because small local models have small context windows. Trusted knowledge
is packed first, unverified notes after it, clearly labelled.

## 6. Four kinds of "learning", not to be confused

| Technique | What changes | Cost | When |
|---|---|---|---|
| Memory (knowledge entries) | What the next model is *told* | Nothing | Now |
| Workflow improvement and compression | How the task is *done* (steps, prompts, scripts) | Owner review time | Now |
| Distillation | A small model is *trained* to imitate a big one on our tasks | Data, compute, evaluation | Phase 6, if justified |
| Fine-tuning | A model's *weights* are adjusted for our tasks | Data, compute, evaluation | Phase 6, if justified |

Only the first two exist in V0.1. Nothing in this system "learns" in the
neural-network sense yet, and no file should claim it does. The recorded runs in
`runs/` are kept so the last two remain possible later. Whether the GTX 1070s can
fine-tune anything useful is an open *hypothesis* for Phase 6.

## 7. Public framework, private overlay

The repository that holds V0.1 is **public**. The design therefore splits:

- **Framework** (this folder): architecture, rules, formats, workers, workflows,
  general knowledge, tools. Safe to be public.
- **Private overlay**: the owner's personal and financial details, reporting obligations, the
  ledger, customers. Never committed to a public repository. Path `private/` is in
  `.gitignore` as a safety net.

Recommended (T-0006): move the whole project to a private repository, where the
overlay can live alongside the framework as ordinary files.

## 8. Known limitations of V0.1

1. **No autonomy.** Nothing runs unless a person or a session starts it. This is
   intended for V0.1, not an oversight.
2. **Safety rules are enforced by tooling and review, not technically.** Anyone
   with write access, including a model in a session, could edit `rules/` or delete
   `STOP`. Acceptable while every run is supervised. Before unattended operation
   (Phase 5) the rules, the STOP check and backups must sit outside the automated
   worker's write access (for example: a separate Windows user for the worker with
   read-only access to `rules/`, and a protected branch).
3. **One model plays every role**, including checking its own work. Independent
   verification needs a second model or the owner. The validator warns when the
   checker is the creator.
4. **Many facts rest on search excerpts** because some official sites could not be
   opened from the research environment. Marked medium confidence.
5. **Untested on the real targets:** `aiw run` was tested against a mock server only;
   `inventory.ps1` was written without a Windows machine.
6. **No notifications** to the phone yet.

## 9. Alternatives considered

| Alternative | Why not now |
|---|---|
| ChatGPT memory, custom GPTs, Claude Projects as the memory | Locked to one vendor and partly opaque. Violates "no permanent dependency". Fine as a convenience *on top of* the files. |
| Notion, Google Docs | Vendor lock-in, weak version history, harder for tools to read. |
| A database | Not readable or editable from a phone without building an app first. |
| Agent frameworks (LangChain, CrewAI, AutoGen ...) | Large, fast-changing dependencies that solve problems V0.1 does not have yet (multi-agent orchestration, tool calling). Revisit in Phase 5 when there are tools and schedules to orchestrate. |
| No-code automation (n8n, Zapier, Make) | Hosting or subscription cost, and the logic would live outside the repository. Revisit in Phase 5. |
| GitHub Actions + GitHub Models as a free cloud brain | GitHub Models was retired on 2026-07-30 (K-0001). |
