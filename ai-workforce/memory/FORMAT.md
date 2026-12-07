# Memory format (knowledge entries)

Version 0.1. One file per piece of knowledge in `memory/knowledge/`, named
`K-0001-short-slug.md`. Create one with `python tools/aiw.py new knowledge "Title"`,
or on the phone by copying `templates/knowledge.md`.

## Why this format

- **Plain Markdown + a small header.** Readable on a phone, by any model, and in 20
  years. No database, no vendor.
- **One fact per file.** Each can be promoted, refuted, linked and reviewed on its own.
  Git shows exactly who changed what and when.
- **Trust is explicit.** The `status` field carries the trust level. A model never has
  to guess whether something was checked.
- **Facts expire.** `review_by` forces a re-check of things that change (prices, free
  tiers, driver support, legal thresholds).

## The header

The header is a strict subset of YAML: `key: value`, inline lists `[a, b]`, or block
lists (`key:` then lines of `  - item`). No nesting and no inline comments, because
URLs contain `#`. Any YAML parser can read it; `aiw.py` reads it with no libraries.

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | `K-0001`. Never reused. The file name starts with it. |
| `title` | yes | One line. |
| `kind` | yes | `fact` (a claim about the world), `lesson` (what worked or failed in our own work), `procedure` (how to do something). |
| `status` | yes | Trust level, see below. |
| `confidence` | no | `low` / `medium` / `high`. How strong the evidence is *within* the status. |
| `domain` | yes | Tags such as `hardware`, `automotive`, `business`, `tools`, `core`. The `pack` command selects knowledge by domain. `core` is always included. |
| `created`, `updated` | yes | `YYYY-MM-DD`. |
| `review_by` | for trusted facts | Date by which it must be re-checked. |
| `created_by` | yes | `owner`, `big-brain:<model>`, `worker:<id>`. |
| `verified_by` | for trusted | Who checked it. Should differ from `created_by`. |
| `sources` | for trusted | URLs or document references. |
| `evidence` | for trusted (if no sources) | What was observed, e.g. a measured benchmark. |
| `tests` | for tested/proven | References to the runs or tasks where the procedure worked. |
| `superseded_by` | if superseded | The replacing entry. |

## The trust ladder

For `fact` and `lesson`:

| Status | Meaning | May be used as fact? |
|---|---|---|
| `observation` | Seen or claimed once. Default for anything new. | No, label as unverified |
| `hypothesis` | Stated as a testable claim; some support. | No, label as unverified |
| `verified` | Primary source read, or two independent reputable sources agree (see rules 1.2-1.3). | **Yes** |
| `refuted` | Shown to be wrong. Kept as a warning. | No |
| `superseded` | Replaced by a newer entry (`superseded_by`). | No |

For `procedure`:

| Status | Meaning | May be used as fact? |
|---|---|---|
| `hypothesis` | An idea for how to do something. | No |
| `tested` | Worked at least once; run recorded in `tests`. | **Yes** |
| `proven` | Worked at least 3 times, no unresolved failure. | **Yes** |
| `refuted` / `superseded` | As above. | No |

Promote with evidence, e.g.:

```
python tools/aiw.py promote K-0012 verified --by owner \
    --source https://example.org/spec.pdf --review-by 2027-06-01
```

## The body

```
<the claim, one or two sentences - this is what goes into prompts>

## Details      context, limits, what the claim does NOT say
## How to use   when a worker should apply it
## History      one line per status change (written by `aiw promote`)
```

Keep the first paragraph short and self-contained. It is the part that is put into
worker prompts.

## How this differs from model training

Writing an entry here changes no model. It changes what the next model is *told*.
This is the cheapest and most portable form of learning, and the first one to get
right. See `docs/ARCHITECTURE.md`, section 6, for how it relates to workflow
compression, distillation and fine-tuning.
