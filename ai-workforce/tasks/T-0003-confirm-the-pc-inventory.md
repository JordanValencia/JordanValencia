---
id: T-0003
title: Confirm the PC inventory with read-only checks (when the owner is home)
status: ready
worker: owner
permission: L1
approved_by: ""
priority: 1
milestone: M2
domains: [hardware]
created: 2026-12-07
updated: 2026-12-07
time_spent_min: 0
cost_nok: 0
revenue_nok: 0
knowledge_out: []
---

## Goal

Replace assumptions about the PC with measured facts before any software is
installed or any GPU plan is made.

## Success criteria

- `docs/HARDWARE.md` inventory table has no "unknown" left except things software
  cannot see.
- The PSU model and wattage are known (read from its label).
- Each GPU's exact model, PCIe slot, link generation and width under load are
  recorded.

## Constraints

Read-only. Nothing is installed, changed or overclocked. The script only reads
system information and writes one text file.

## Plan

1. On the PC, open PowerShell (no admin needed) in the `ai-workforce/tools` folder.
2. Run: `powershell -ExecutionPolicy Bypass -File .\inventory.ps1`
   (this bypass applies to this one run only and changes no setting).
3. It writes `inventory-<date>.txt` next to the script. It deliberately leaves out
   serial numbers, the computer name and user names. Read it before sharing anyway,
   then paste it into a session or commit it.
4. Read the PSU label (switch off and unplug first if the side panel must come
   off): brand, model, wattage, and how many PCIe 6/8-pin power cables it has.
5. Note which slot each GPU sits in (top/middle/bottom) and which M.2 slot, if any,
   is used.

## Log

_(the script was written on Linux and has not been run on Windows yet; if it
fails, paste the error, which is itself useful)_

## Result

## Verification

## Lessons
