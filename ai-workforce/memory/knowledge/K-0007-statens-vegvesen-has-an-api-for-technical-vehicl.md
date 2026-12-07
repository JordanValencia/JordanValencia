---
id: K-0007
title: Statens vegvesen has an API for technical vehicle data (needs Norwegian eID and an API key)
kind: fact
status: hypothesis
confidence: medium
domain: [automotive, tools]
created: 2026-12-07
updated: 2026-12-07
review_by: ""
created_by: worker:research
verified_by: ""
sources:
  - https://www.vegvesen.no/kjoretoy/kjop-og-salg/kjoretoyopplysninger/api-er-for-tekniske-kjoretoyopplysninger/
  - https://data.norge.no/en/datasets/8da5100b-c9ce-3379-bb35-384259bd49b7
evidence: ""
tests: []
---

Statens vegvesen offers an API for technical vehicle data (no owner data) by registration number or VIN. Anyone with Norwegian electronic ID (BankID, Buypass, Commfides) can order an API key; approval is automatic. A third-party catalogue says the limit is 50,000 calls per key per day. Whether it is free of charge was not stated explicitly in what was seen.

## Details

The owner-data API is a different, paid product (about 2,640 NOK/month excl. VAT for the smallest tier, per a vegvesen price table). That one is not needed.

## How to use

Candidate for automating step 1 of the used-car report (EXP-001) once demand is proven. Getting a key is an L3 action (the owner's eID, terms acceptance).

## History

- 2026-12-07: recorded as hypothesis during T-0002
