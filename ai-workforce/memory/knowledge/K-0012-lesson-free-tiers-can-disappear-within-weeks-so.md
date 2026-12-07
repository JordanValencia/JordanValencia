---
id: K-0012
title: "Lesson: free tiers can disappear within weeks, so never make one a dependency"
kind: lesson
status: verified
confidence: high
domain: [core, tools]
created: 2026-12-07
updated: 2026-12-07
review_by: 2028-12-01
created_by: big-brain
verified_by: big-brain
sources: []
evidence: "K-0001: GitHub Models went from 'closed to new customers' (2026-06-16) to fully retired (2026-07-30) in six weeks, while third-party lists still recommended it months later."
tests: []
---

Any free service can be withdrawn at short notice. The architecture must keep working, perhaps more slowly or manually, if any single free service disappears. Use free tiers as optional accelerators behind a replaceable adapter, never as load-bearing parts.

## Details

The V0.1 design first planned GitHub Actions + GitHub Models as a free cloud "brain". The verification step found the service had been retired four months earlier. Without that check the first build would have been built on something that no longer exists.

## How to use

For every external service, record in docs/TOOLS.md: what breaks if it disappears, and the fallback. Re-verify free tiers before relying on them (review_by at most 6 months).

## History

- 2026-12-07: verified from K-0001; folded into ADR-005 and rules 1.4
