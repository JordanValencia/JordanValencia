---
id: WF-0001
title: Learning loop (applies to every task)
version: 0.1
status: draft
owner_approved: true
changelog:
  - "0.1 (2026-12-07): first version, from the project handover's 10-step loop"
---

Follow these steps for every task. Write the output of each step into the task's
sections so that the next model, or the next run, can continue where you stopped.

1. **Understand.** Restate the goal in one sentence. If the goal is ambiguous, list
   the possible readings and pick the most likely one, or ESCALATE if picking wrong
   would waste real effort or money.
2. **Constraints and success criteria.** List them. If the task has none, write
   checkable ones before starting ("a report with at least 3 independent sources
   for every claim marked VERIFIED").
3. **Break down.** Split into steps small enough that each has a visible result.
4. **Plan.** Order the steps. Note which knowledge (K- ids) and which workflow you
   are relying on. Note the permission level each step needs. If any step is above
   your level, stop and ESCALATE that step.
5. **Execute** with the permitted tools only.
6. **Verify** against the success criteria, not against your own confidence. Check
   every important claim's source level (rules 1.2-1.3).
7. **Find errors and waste.** What went wrong? What took long? What did you look up
   that should have been in the knowledge base already? What did you do that a
   script could do?
8. **Record lessons** as tagged lines (`LESSON:` and `FACT:`). They enter memory as
   observations. Be specific: "Search MSI's spec page with the exact board name plus
   'Specification'; the manual PDF has the lane-sharing table" is useful; "be
   thorough" is not.
9. **Improve the workflow.** If a lesson changes how this kind of task should be
   done, propose the change (`NEXT: update WF-xxxx: ...`). Do not edit the workflow
   in the same run that discovered the problem.
10. **Test the improvement** on the next similar task. When it works, the procedure
    is promoted (`tested`, then `proven` after 3 uses).

**Know your limits.** Saying "I don't know", "I could not verify this", or "this
needs the owner" is a correct result. A confident guess is a failed task.
