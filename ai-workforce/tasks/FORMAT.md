# Task format

Version 0.1. One file per task in `tasks/`, named `T-0001-short-slug.md`. Create one
with `python tools/aiw.py new task "Title" --worker research`, or on the phone by
copying `templates/task.md` (GitHub web: Add file -> Create new file).

## Header fields

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | `T-0001`. Never reused. |
| `title` | yes | Starts with a verb: "Verify ...", "Build ...", "Decide ...". |
| `status` | yes | See lifecycle below. |
| `worker` | yes | A worker id from `workers/`, or `owner` for tasks only the human can do. |
| `permission` | yes | `L0`-`L3`, the highest level the task needs (see `rules/PERMISSIONS.md`). |
| `approved_by` | for L3 | Must be `owner` before an L3 task can become `active` or `done`. |
| `priority` | no | 1 (now), 2 (soon), 3 (later). |
| `milestone` | no | `M0`-`M6` from `docs/MILESTONES.md`. |
| `domains` | no | Same tags as knowledge `domain`. Decides which knowledge goes into the prompt. |
| `created`, `updated` | yes | `YYYY-MM-DD`. |
| `time_spent_min` | yes (0 is fine) | Human minutes spent. Model time is in `runs/`. |
| `cost_nok` | yes (0 is fine) | Money spent. |
| `revenue_nok` | yes (0 is fine) | Money earned from this task. |
| `knowledge_out` | no | K- entries this task produced. `aiw ingest` fills it. |

## Lifecycle

```
inbox -> ready -> active -> review -> done
            \        \
             -> blocked (waiting for owner, info or permission) -> ready
any -> dropped (with a reason in the Log)
```

- `inbox`: captured, not yet thought through.
- `ready`: success criteria written; can start.
- `active`: someone is working on it.
- `review`: a result exists and needs checking (`aiw ingest` moves tasks here).
- `blocked`: an ESCALATE, a missing answer or a missing permission.
- `done`: success criteria met and verified.

## Body sections and the learning loop

The sections follow the 10-step learning loop (`workflows/WF-0001`):

| Section | Loop step |
|---|---|
| Goal | 1. Understand the task |
| Success criteria, Constraints | 2. Constraints and success criteria |
| Plan | 3-4. Break down and plan |
| Log | 5. Execute (dated entries, links to `runs/`) |
| Result | the deliverable |
| Verification | 6. Verify the outcome |
| Lessons | 7-8. Errors, inefficiencies, lessons (each reusable one becomes a K- entry) |

Steps 9-10 (improve and test the workflow) happen in the workflow file, as a new
version, referenced from the Lessons section.

## Runs

Every model reply is saved unchanged in `runs/T-0001/<timestamp>.md` with the model
name, the endpoint and timing in its header. This is the task history. It survives a
change of model and lets a future model, or a fine-tuning dataset, learn from it.
