# Hardware

Every line is marked: **[V]** verified (see the K- entry), **[O]** owner-reported,
**[H]** hypothesis (to measure or verify), **[?]** unknown.

## Inventory

| Component | Value | Mark | To confirm in T-0003 |
|---|---|---|---|
| CPU | AMD Ryzen 5 5600X (6 cores, 12 threads) | [O] | Model as Windows reports it |
| Motherboard | MSI X370 GAMING PRO CARBON (non-AC, as reported) | [O] | AC or non-AC; BIOS version |
| GPUs | 3 x NVIDIA GTX 1070, 8 GB each | [O] | Exact card models (partner boards differ in power and cooling); slot of each; PCIe link under load |
| GPU memory | 3 x 8 GB, **not** one 24 GB pool; software must split work across the cards | [V] general fact | |
| RAM | 28 GB (8 + 8 + 4 + 8 GB, mixed sizes) | [O] | Actual running speed; mixed modules may run slower than rated |
| Storage | 128 GB SSD + 2 x 1 TB HDD | [O] | Which drive has Windows; free space; drive health |
| PSU | **Unknown** | [?] | Brand, model, wattage, number of PCIe power cables. Three GTX 1070s need a substantial PSU; this is the most important unknown before running all three under load |
| OS | Windows 10 | [O] | Version (22H2 needed) and ESU enrolment (K-0005) |
| BIOS | Latest available, flashed about Nov 2026 | [O] | Version string |

## Verified facts that shape the plan

**PCIe layout (K-0002, medium confidence).** With three GPUs the slots run at
**x8 Gen3 + x8 Gen3 + x4 Gen2** (the third slot comes from the X370 chipset). Two M.2
slots: **M2_1** (PCIe 3.0 x4 from the CPU) and **M2_2** (PCIe 2.0 x4 from the
chipset). **An NVMe SSD in M2_2 disables the third GPU slot. A future NVMe goes in
M2_1.** Check the manual's lane-sharing table for the SATA interaction (unresolved).

**GPU software support (K-0003, medium).** The R580 driver branch is the last for the
GTX 1070; the 590 branch dropped Pascal. CUDA 13 removed Pascal; use CUDA 12.x builds
(with sm_61), or a Vulkan backend. **Do not install a driver from the 590 branch or
newer.**

**Windows 10 (K-0005, high).** Security updates continue until **12 October 2027** for
PCs enrolled in consumer ESU (version 22H2, Microsoft account sign-in to enrol). No
forced OS change now. Decide Windows 11 vs Linux during Phase 4, and no later than
mid-2027. The 5600X is a supported Windows 11 CPU [H: check Microsoft's list and
that fTPM is enabled before relying on it].

## What the PC can probably do (hypotheses for T-0004 to measure)

| Configuration | Expectation [H] |
|---|---|
| One GTX 1070 (8 GB) | Models of about 7-9 billion parameters at 4-6 bit quantisation, moderate context length. Good for repetitive specialist tasks: extraction, classification, summaries, drafts |
| Three GTX 1070s, layer split | Dense models up to about 30B at 4-bit, slower than one card per token; or mixture-of-experts models of similar total size with few active parameters, which should be much faster |
| 70B-class models | Do not fit at useful quality; spilling into system RAM would make them very slow |
| Speed ceiling | Generation speed is limited mainly by memory bandwidth (GTX 1070: 256 GB/s [H]); roughly, tokens/s cannot exceed bandwidth divided by the bytes read per token |
| Third card on PCIe 2.0 x4 | Little effect on layer-split generation; slower model loading; would hurt tensor/row split |
| Training / fine-tuning | Pascal has weak FP16 (K-0014, unverified); fine-tuning anything useful is doubtful. Phase 6 question |

**Likely consequence:** local models serve the specialist workers with proven
workflows; the Big Brain role stays with the most capable model available, local or
not, until benchmarks say otherwise.

## Power and running cost [H]

NVIDIA's reference board power for the GTX 1070 is about 150 W [H: partner cards
differ]. Rough planning numbers, to be replaced by `nvidia-smi` measurements:

- Three GPUs working plus the rest of the PC: on the order of 400-550 W.
- Idle: on the order of 60-120 W for the whole PC.
- Monthly cost = kWh x the owner's all-in price per kWh (energy + grid fee + VAT,
  from the electricity bill). Example: 4 hours of full load a day at 0.5 kW is
  60 kWh a month; at 1.5 NOK/kWh that is 90 NOK. Running 24/7 idle at 0.1 kW is
  72 kWh, about 108 NOK.

Design rule: GPUs work on demand; the system does not keep models loaded and
cards busy around the clock unless a measured benefit pays for the electricity.

## Storage plan

- The 128 GB SSD is for Windows. Do not put models on it.
- Models, the repository and logs go on a 1 TB HDD. Loading a model from an HDD is
  slow (tens of seconds to minutes), but once in VRAM, generation speed is
  unaffected [H].
- Future, when revenue justifies it (not now): a 2 TB NVMe in **M2_1**. Check
  compatibility and price at the time.

## Permission mapping for the PC

| Action | Level |
|---|---|
| Read sensors, `nvidia-smi`, start/stop the system's own model servers, choose which GPU runs which model | L1 |
| Install approved software, change model/engine settings, run benchmarks | L2 (software must be on the approved list in `rules/PERMISSIONS.md`) |
| Drivers, BIOS, firmware, overclocking, power-limit increases, fan curves, disk partitioning, firewall, remote access | L3 |
