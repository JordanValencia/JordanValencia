# Decision log

Append-only. Each entry keeps the *why*, so a later model or the owner can judge
whether the reason still holds. To change a decision, add a new entry that
supersedes the old one; do not edit the old one.

Format: context, decision, reasons, alternatives, consequences, status.

---

## ADR-001: The git repository of plain-text files is the system of record

*2026-12-07. Status: accepted (Big Brain; owner to confirm).*

**Context.** The handover requires memory, workflows, worker definitions, task
history and configuration to survive the loss of any model, including ChatGPT.

**Decision.** All of it lives as Markdown files with a small YAML-subset header in a
git repository. Models read from it and write to it; none holds state of its own.

**Reasons.** Readable by every model and every person, on a phone or a PC, now and in
20 years. Git gives a full history and rollback for free, which the handover's
"retain working versions and recovery points" requires. No vendor. Works offline.

**Alternatives.** Vendor memory features, Notion, a database (see
`ARCHITECTURE.md`, section 9).

**Consequences.** Some friction on the phone (editing files in a browser). The tool
`aiw.py` does the bookkeeping on any machine that has Python.

## ADR-002: Public framework, private overlay; recommend a private repository

*2026-12-07. Status: accepted for V0.1; final choice is the owner's (T-0006).*

**Context.** The only repository available to the build session is the owner's
public GitHub profile repository. Anything pushed there is public, on any branch.

**Decision.** V0.1 contains no personal or financial details. The design has
a private overlay for them. Recommended next step: a private repository.

**Reasons.** The handover includes personal and financial details that must not be
published. Publishing cannot be fully undone.

**Consequences.** Until T-0006 is decided, the system cannot hold its owner's
financial context, so T-0005 waits.

## ADR-003: Workers are role definitions, not separate processes or models (V0.1)

*2026-12-07. Status: accepted.*

**Context.** The handover's core idea is a Big Brain plus specialist workers, and
eventually specialised, compressed models.

**Decision.** In V0.1 a worker is a file (role, permissions, workflows, escalation
rules). Any model can play it. Specialisation lives in versioned workflows and
knowledge.

**Reasons.** With one model available at a time, separate processes add complexity
and no capability. The handover itself says to get workflow reuse right before
investing in model training. This keeps every option open: the same worker file
can later be run by a dedicated small model on its own GPU.

**Consequences.** Self-checking: the same model may create and verify. Mitigated by
the owner's review and the validator's warning, and later by a QA worker on a
different model.

## ADR-004: One model interface: a plain-text pack, or the OpenAI-compatible API

*2026-12-07. Status: accepted.*

**Decision.** `aiw pack` produces one self-contained prompt; `aiw run` sends it to any
endpoint that speaks the OpenAI-compatible `/chat/completions` API.

**Reasons.** Copy/paste works with any chat app, including free ones, today. The
OpenAI-compatible API is what local servers (llama.cpp's server, Ollama) and many
cloud providers offer, so moving from cloud to the PC is a change of two settings
(`AIW_BASE_URL`, `AIW_MODEL`), not a rebuild. Providers with other APIs get a small
adapter when needed.

**Consequences.** Model-specific features (tool calling, file upload) are not used in
V0.1. That fits ADR-007.

## ADR-005: No free tier may be load-bearing

*2026-12-07. Status: accepted.*

**Context.** The first design used GitHub Actions + GitHub Models as a free, always-on
cloud brain. Verification found GitHub Models had been retired on 2026-07-30 (K-0001).

**Decision.** Every external service is optional and has a written fallback
(`TOOLS.md`). The system must keep working, perhaps manually, if any one disappears.

**Reasons.** K-0012. Also: 0 NOK budget means no paid replacement if a free service
vanishes.

**Consequences.** Unattended operation waits for the PC (Phase 5) instead of renting
cloud compute.

## ADR-006: Explicit trust ladder; discoveries enter as observations

*2026-12-07. Status: accepted.*

**Decision.** observation -> hypothesis -> verified (facts and lessons);
hypothesis -> tested -> proven (procedures). Only verified/tested/proven knowledge is
given to workers as fact. Promotion needs recorded evidence and a named checker.
Trusted facts carry a re-check date.

**Reasons.** The handover requires that unverified discoveries never silently become
trusted instructions. Making trust a field, checked by the validator, enforces it
mechanically instead of by good intentions.

## ADR-007: In V0.1, workers produce text only; the owner performs external actions

*2026-12-07. Status: accepted.*

**Reasons.** It is the strongest available safety property while there is no
technical enforcement of permissions. Tool access will be added one tool at a time,
each with its own permission level, from Phase 2.

## ADR-008: The first worker is the Research worker

*2026-12-07. Status: accepted.*

**Reasons.** Every other worker depends on correct information (hardware choices,
business validation, rules). It is the deliverable of the first business
experiment. It works with free chat models. Its output is checkable (sources), which
makes the learning loop measurable.

## ADR-009: The first business experiment is the used-car research report, tested on demand before anything is built for it

*2026-12-07. Status: proposed; owner to confirm.*

**Reasons.** It uses the owner's real expertise (the only defence against "a
customer could ask a free chatbot"), costs nothing to start, needs no physical
presence, and repeats with the same structure. See `business/EXP-001-...md`,
including its kill criteria.

**Consequences.** Infrastructure work is limited to what EXP-001 and the PC
migration need.

## ADR-010: Hardware: no purchases; measure before deciding; NVMe in M2_1 only

*2026-12-07. Status: accepted.*

**Reasons.** 0 NOK budget. Verified facts: three GPUs run at x8/x8/x4-Gen2 and a PCIe
SSD in M2_2 disables the third GPU slot (K-0002). Pascal needs CUDA 12.x builds and
an R580 driver (K-0003). Windows 10 is covered by security updates until 2027-10-12
if enrolled (K-0005), so the OS question can wait until Phase 4 but not past mid-2027.
Everything else (model sizes, speeds, power cost) is measured in T-0004 before any
decision.

## ADR-011: Python standard library only for project tooling

*2026-12-07. Status: accepted.*

**Reasons.** Nothing to install except Python itself; runs the same in a cloud
session, on Windows and on Linux; no dependency can break or disappear. A YAML
subset is parsed by hand for the same reason.
