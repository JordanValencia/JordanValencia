---
id: K-0002
title: "MSI X370 GAMING PRO CARBON: PCIe and M.2 lane layout (3 GPUs = x8/x8/x4 Gen2)"
kind: fact
status: verified
confidence: medium
domain: [hardware]
created: 2026-12-07
updated: 2026-12-07
review_by: 2028-12-01
created_by: worker:research
verified_by: big-brain
sources:
  - https://www.msi.com/Motherboard/X370-GAMING-PRO-CARBON/Specification
  - https://www.tweaktown.com/reviews/8175/msi-x370-gaming-pro-carbon-motherboard-review/index.html
  - https://www.hwcooling.net/en/msi-x370-gaming-pro-carbon-a-convenient-choice-for-ryzen-7-en/
  - https://thepcenthusiast.com/msi-x370-gaming-pro-carbon-am4-motherboard-review/2/
evidence: ""
tests: []
---

With a Ryzen CPU, the two upper full-length slots are PCIe 3.0 from the CPU and run x16/x0 or x8/x8; the third full-length slot is PCIe 2.0 x4 from the X370 chipset. With three GPUs the cards therefore get x8 (Gen3), x8 (Gen3) and x4 (Gen2). The board has two M.2 slots: M2_1 is PCIe 3.0 x4 from the CPU (NVMe); M2_2 is PCIe 2.0 x4 from the chipset, and a PCIe SSD in M2_2 disables the third full-length slot.

## Details

- Seen via search-result excerpts of MSI's specification page and of three independent reviews, which agree on the claims above. msi.com could not be opened from the research environment (network block), so the manual itself was not read.
- Unresolved: one source says using both M.2 slots *and all SATA ports* disables the third slot; another mentions only M2_2. Check the manual's lane-sharing table on the PC.
- Not covered: exact slot labels as printed on the board; whether any PCIe x1 slot shares lanes with the third full-length slot.
- Practical: the GPU in the bottom slot has about 2 GB/s to the system (PCIe 2.0 x4). Expected to matter for model loading and for tensor-parallel splitting, much less for layer-split inference. That is a hypothesis to benchmark, not a fact.

## How to use

A future NVMe SSD must go in **M2_1**, or the third GPU loses its slot. Prefer layer-split (not row/tensor-split) multi-GPU inference until benchmarks say otherwise.

## History

- 2026-12-07: verified (medium) during T-0001
- 2026-12-07: researched and checked in the same cloud session (no independent checker yet; owner spot-check welcome)
