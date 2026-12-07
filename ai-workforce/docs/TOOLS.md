# Tools: what is used, what it costs, what happens if it disappears

Rule (ADR-005): nothing here may be load-bearing unless it is under the owner's
control (the files, Python, the PC). **[V]** verified, **[H]** unverified.

## In use now

| Tool | Used for | Cost | Known limits | If it disappears |
|---|---|---|---|---|
| Git + a GitHub repository | System of record, history, rollback | Free | Current repo is public (ADR-002) | Any git host, or a plain folder on the PC; git itself is local |
| github.com in Safari (iPhone) | Read files, create/edit tasks, approve, STOP | Free | Typing on a phone; one file at a time | Any git host's web editor |
| GitHub mobile app | Reading, notifications | Free | Editing files is limited [H] | Safari |
| Python 3 + `tools/aiw.py` | Validate, pack, ingest, run, promote, status | Free | Needs a computer or a session | Every step can be done by hand in the files |
| ChatGPT Free | Big Brain or worker by copy/paste | Free | Usage limits; cannot read a private repository; features change | Any other chat model |
| Claude Code cloud session | Built V0.1: reads/writes the repository, researches, runs Python | Depends on the owner's plan [?] | Session containers are temporary; work survives only if pushed | ChatGPT by copy/paste, or the PC |

## Candidates (not adopted; each needs a task and, if it involves an account or money, owner approval)

| Tool | For | Status |
|---|---|---|
| llama.cpp | Local inference on the GTX 1070s, OpenAI-compatible server | Strong candidate; needs a CUDA 12.x (sm_61) or Vulkan build (K-0003). T-0004 |
| Ollama | Simpler local inference | Candidate; Pascal support conditions unclear (K-0004) |
| Windows Task Scheduler | Phase 5 scheduling | Built into Windows; free |
| Statens vegvesen technical-data API | Automating EXP-001's data step | Needs owner's eID and an API key (K-0007); only after demand is proven |
| Free API tiers (Groq, OpenRouter, Mistral) | Optional cloud model calls through `aiw run` | Limits unverified and volatile; may train on inputs; never with private data (K-0011) |
| A free iOS Python app (e.g. a-Shell) | Running `aiw.py` on the phone | [H] untested |
| A push-notification service with an iOS app (e.g. ntfy) | Phase 5 phone notifications | [H] untested; check privacy and self-hosting |
| Remote access to the PC from the phone | Phase 5 | L3 security decision; research first |

## Rejected or unavailable

| Tool | Why |
|---|---|
| GitHub Models | Retired 2026-07-30 (K-0001) |
| Working Copy (iOS) as a free editor | Pushing needs the paid unlock (K-0013) |
| Gemini API free tier | Terms appear to require paid services for developers in the EEA, which includes Norway (K-0011, unverified) |
| vLLM, ExLlama, FlashAttention stacks on the GTX 1070 | Expected not to support or suit Pascal (K-0014, unverified) |
