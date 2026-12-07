---
id: WF-0002
title: Verified research
version: 0.1
status: draft
owner_approved: true
changelog:
  - "0.1 (2026-12-07): first version; used on T-0001 and T-0002 in the same session"
---

Use for any question whose answer must be correct: hardware compatibility, software
support, vehicle faults, prices, rules and regulations, market facts.

## Steps

1. **Pin the question.** Write the exact question and the exact object, with model
   numbers, versions, years and country. "MSI X370 GAMING PRO CARBON (non-AC), PCIe
   lane split with 3 GPUs" and not "the motherboard". Wrong object = wrong answer.
2. **Check memory first.** Use trusted knowledge from the pack. Note any knowledge
   whose `review_by` has passed: it must be re-checked, not reused.
3. **Choose sources by level** (rules 1.2): manufacturer or regulator first, then
   official docs, then independent testing, then forums. For each claim note the
   level of the best source you actually read.
4. **Search narrowly.** Use the exact product name plus the document type
   ("Specification", "manual", "release notes", "changelog"), the official domain,
   and the current year. Prefer the official changelog over news about it.
5. **Read, do not skim summaries.** A search engine's summary is a pointer, not a
   source. If you could only see a summary, say so and lower the status.
6. **Cross-check.** Every important claim needs one primary source or two
   independent reputable ones. When sources conflict, report both versions and do
   not pick one silently.
7. **Watch for time.** Check the date of every source. Support status, prices and
   free tiers change within weeks. If the newest source is older than 6 months, say
   so.
8. **Label every claim:** VERIFIED / LIKELY / UNVERIFIED / CONFLICTING, with source.
9. **Separate what the answer does not cover.** List what remains unknown and how
   it could be found (a manual page, a measurement, a question for the owner).
10. **Capture reusable facts** as `FACT:` lines with their source, and process
    improvements as `LESSON:` lines.

## Report shape

```
Question (exact)
Short answer (2-4 lines, with the confidence level)
Findings: one line per claim - status - source
Conflicts and unknowns
What to do with this (practical implication)
Sources (full list, with which ones were read directly)
```

## Quality checklist (run it before answering)

- [ ] Exact object identified (model, version, year, country)?
- [ ] Every VERIFIED claim has a primary source or two independent ones?
- [ ] Every source's date checked?
- [ ] Conflicts reported, not hidden?
- [ ] Unknowns listed?
- [ ] No safety-critical instruction presented as certified advice?
