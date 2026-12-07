# EXP-001: Used-car pre-purchase research report

| | |
|---|---|
| Status | Designed, not started |
| Owner decisions needed | T-0005 (reporting rules), T-0007 (pick sample models), approval to post offers (L3) |
| Worker | Research (WF-0002) |
| Budget | 0 NOK |
| Milestones | M3 (demand signal), M4 (first 100 NOK), M5 (repeatable) |

## The idea

A buyer looking at a specific used car sends the listing. Within 24 hours they get
a short report on **that model, engine and gearbox**: known weak points and what they
cost to fix, recalls and how to check them, what to inspect and test on the
viewing, which service records to ask for, and red flags. Researched with AI,
checked by the owner, who has hands-on diagnostics and repair experience (Volvo and
Land Rover especially).

It is **not** a physical inspection and is never sold as one.

## Why this one first

| Criterion | Assessment |
|---|---|
| Real customers | Used cars change hands constantly in Norway and NAF advises buyers to get a condition report on cars over five years old (K-0010). Whether they will pay for *desk research* is unproven: that is the experiment. |
| Start cost | 0 NOK. Free public data (K-0006), free chat models, the owner's knowledge. |
| Repeatable | Same report structure every time; the knowledge base grows per model, so popular models get faster and better. |
| Automation potential | High: the data lookup, fault research and drafting can be automated step by step; the owner's review stays. |
| Physical presence | None. |
| Owner's edge | Real automotive diagnostics experience, so he can tell a real fault pattern from forum noise. This is the core of the offer. |
| Risk | Low money risk; liability risk handled by scope and disclaimer (below). |

## The critical assumption (challenge this first)

**Why would anyone pay 99 NOK when they can ask a free chatbot themselves?**

If the honest answer is "they wouldn't", the experiment fails, whatever the
software does. The report must be visibly better than a free AI answer in ways a
buyer cares about:

1. **Checked by a person who knows cars**, who removes wrong or generic claims.
   Free chatbots produce confident, plausible and partly wrong fault lists.
2. **Sources for every claim**, so the buyer can show the seller.
3. **Specific to the exact engine and gearbox variant** and to Norway (road salt
   and rust, EU-kontroll data, Norwegian price levels).
4. **An inspection checklist for this car**, usable on the viewing.
5. **Accountability**: a named person stands behind it.

The validation plan tests this directly: sample reports are shown next to what a
free chatbot gives for the same car, and people are asked which they would pay for.

## Report template (v0.1)

```
1. The car: make, model, generation, engine code, gearbox, year, mileage (from the listing)
2. Public data: EU-kontroll status and next due date; technical data from
   vegvesen.no matched against the listing (power, engine, weight)
3. Known weak points: one line each - what fails, typical mileage/age, symptoms,
   rough repair cost range - status label - source
4. Recalls and service campaigns: how to check this VIN, known campaigns with sources
5. Viewing and test-drive checklist for this car
6. Questions for the seller, and documents to ask for (service history items
   specific to this engine, e.g. timing belt interval, gearbox oil service)
7. Red flags: walk away if ...
8. Limits: not a physical inspection; AI-assisted research reviewed by the owner;
   no repair instructions; recommend a physical inspection for an expensive car
```

## Validation plan

| Step | What | Permission | Done when |
|---|---|---|---|
| 1 | Competitive scan (T-0002) | L1 | Done (in review): free data vs ~2,490 NOK inspections; gap exists |
| 2 | Two sample reports (T-0007), with time measured | L1 | Owner has reviewed both |
| 3 | Reporting rules checked (T-0005). **Must be done before step 4**: depending on a person's tax and income situation, even unpaid work on a business can have reporting consequences. | L1 research, L3 decision | Owner has read the answer sheet |
| 4 | Owner shows the samples, next to a free chatbot answer, to 5-10 people who buy or sell used cars (friends, family, car-interested contacts) and asks: useful? better than the free answer? would you pay 99 NOK? | L3 | 5+ answers recorded |
| 5 | Offer the first 5 reports free in exchange for honest feedback, posted by the owner *as himself* where self-promotion is allowed (check each community's rules first) | L3 | 5 requests or 3 weeks passed |
| 6 | Offer at 99 NOK | L3 | First paid order = M4 |

## Measurements (per report)

Owner minutes; model time (from `runs/`); number of sources; corrections the owner
had to make; customer rating 1-5; "would you pay, and how much?"; where the
customer came from. Kept in the task file of each order. Customer names and
contact details go only in the private overlay.

## Decision rules (set before the data comes in)

- **Continue to M4** if, within 3 weeks of step 5: at least 5 genuine requests, at
  least 3 say they would pay 99 NOK or more, average rating 4/5 or better.
- **Change the channel once** if fewer than 3 genuine requests come in. If the
  second channel also fails, **park EXP-001** and score the next candidate in
  `business/README.md`.
- **Redesign the workflow or raise the price** if owner time is still above 60
  minutes per report after 5 reports.
- **Stop immediately** if any report causes real harm or a complaint that shows a
  quality gap, until the cause is fixed.

## Guardrails

- Never sold or described as an inspection or a guarantee. Always recommend a
  physical inspection for expensive cars.
- No repair instructions for safety-critical systems (brakes, steering, airbags,
  high-voltage); point to workshops and official procedures.
- No owner look-ups of vehicles (personal data), no Statens vegvesen logo, no
  presenting public data as our own (K-0006).
- Respect each platform's terms; no automated scraping of listing sites; the
  customer sends the listing.
- All income recorded and reported (rules 4.2).
- Every offer says the research is AI-assisted and reviewed by the owner.
