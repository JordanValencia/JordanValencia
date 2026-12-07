---
id: T-0006
title: Decide where the project lives (public profile repository or a new private one)
status: ready
worker: owner
permission: L3
approved_by: ""
priority: 1
milestone: M0
domains: [core]
created: 2026-12-07
updated: 2026-12-07
time_spent_min: 0
cost_nok: 0
revenue_nok: 0
knowledge_out: []
---

## Goal

Give the project a home where its full memory, including personal and financial
context, can be stored safely.

## Success criteria

The owner has chosen one option below, and the choice is recorded in
`docs/DECISIONS.md`.

## Constraints

The current repository is the owner's public GitHub profile repository: everything
pushed to it, on any branch, is visible to anyone. V0.1 therefore contains no
personal details.

## Options

1. **Recommended: a new private repository (free on GitHub),** for example
   `ai-workforce`. Move this folder there with its history. The project's memory
   can then hold the private overlay: personal finances, reporting obligations,
   the ledger, customer details. The public profile repository goes back to being
   just a profile.
2. Keep everything here, public, and keep personal data somewhere else entirely
   (notes app, paper). Simpler, but the system's memory would be split, which
   weakens the "everything is in the files" design.
3. Two repositories: a public framework (this folder) and a private overlay with the
   personal parts. Most flexible, more to manage. Possible later; not needed now.

## Log

## Result

## Verification

## Lessons
