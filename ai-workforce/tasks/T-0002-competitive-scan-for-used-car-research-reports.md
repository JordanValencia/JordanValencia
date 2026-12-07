---
id: T-0002
title: Scan what Norwegian used-car buyers already use and pay for pre-purchase checks
status: review
worker: research
permission: L1
approved_by: ""
priority: 1
milestone: M3
domains: [automotive, business]
created: 2026-12-07
updated: 2026-12-07
time_spent_min: 0
cost_nok: 0
revenue_nok: 0
knowledge_out: [K-0006, K-0007, K-0008, K-0009, K-0010]
---

## Goal

Find out what a used-car buyer in Norway can already get, free or paid, before
buying, so that EXP-001 is priced and positioned against reality, not guesses.

## Success criteria

- At least 3 alternatives identified, each with its price or "price unknown".
- Free official sources identified and what they do and do not show.
- Every claim labelled with its source and status.

## Constraints

Public sources only. No contact with businesses or people (L3).

## Plan

1. Official free sources (Statens vegvesen).
2. Physical inspections (NAF, brand workshops): what and how much.
3. Online history reports (carVertical).
4. Recall lookups.

## Log

- 2026-12-07 First run, done by the Big Brain session using WF-0002 v0.1.

## Result

| Option | What it gives | Price | Status |
|---|---|---|---|
| vegvesen.no lookup | Technical data, EU-kontroll status; owner and odometer only after BankID login | Free | VERIFIED (K-0006) |
| Vegvesen technical-data API | Same data, machine-readable; needs eID + API key | Free? | UNVERIFIED (K-0007) |
| Bertel O. Steen tilstandskontroll | Physical inspection, test drive, report | 2,490 NOK | VERIFIED (K-0010) |
| NAF Test Eierskifte | Physical inspection of body, lights, brakes, steering, chassis, engine | Unknown | VERIFIED exists, price unknown |
| carVertical (operates in Norway) | Vehicle history report, market value | Unknown | Exists; price unknown |
| Manufacturer recall lookups | Open recalls by VIN (e.g. BMW Norway) | Free | Per brand; no central Norwegian lookup found |

**Gap observed:** between free raw data and a ~2,500 NOK physical inspection there
is room for a cheap desk-research report about *this model's* known weak points,
recalls and what to inspect. NAF itself writes that typical faults are hard for
non-experts to spot. That supports the idea. It does not prove anyone will pay.
That is what EXP-001 tests.

## Verification

Sources were seen via search-result excerpts, not opened directly (see K-0015).
Prices for NAF and carVertical were not found: unknown, not guessed.

## Lessons

- LESSON (observation): Norwegian queries ("pris", "tilstandskontroll") found the
  providers' own pages; English queries found mostly international content.

## Suggested next

- Find NAF Test Eierskifte's and carVertical's Norwegian prices (their own pages).
- Find whether Volvo Cars Norway offers a public VIN recall lookup.
