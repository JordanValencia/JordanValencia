---
id: K-0003
title: "GTX 1070 (Pascal) software support: R580 is the last NVIDIA driver branch; CUDA 13 dropped Pascal"
kind: fact
status: verified
confidence: medium
domain: [hardware, llm-engines]
created: 2026-12-07
updated: 2026-12-07
review_by: 2027-06-07
created_by: worker:research
verified_by: big-brain
sources:
  - https://www.tomshardware.com/pc-components/gpu-drivers/nvidia-to-axe-maxwell-pascal-and-volta-gpus-with-end-of-driver-support-580-series-drivers-will-be-the-last-to-support-gtx-900-and-1000-cards
  - https://www.tomshardware.com/pc-components/gpus/nvidia-to-drop-cuda-support-for-maxwell-pascal-and-volta-gpus-with-the-next-major-toolkit-release
  - https://www.kitguru.net/components/graphic-cards/joao-silva/nvidia-drops-maxwell-and-pascal-support-with-new-linux-590-branch-drivers/
  - https://www.neowin.net/news/nvidia-is-soon-ending-driver-support-for-some-of-its-most-legendary-graphics-cards/
evidence: ""
tests: []
---

NVIDIA's R580 driver branch (shared by Windows and Linux) is the last to support Maxwell, Pascal and Volta GPUs, including the GTX 1070; the 590 branch dropped them. CUDA 12.x is the last toolkit line that can build code for Pascal (sm_61); CUDA 13 removed it. Local AI software for the GTX 1070 must therefore use CUDA 12.x builds and an R580 (or older supported) driver.

## Details

- Seen via search-result excerpts of several independent news reports that cite NVIDIA's own deprecation notice and CUDA 12.9 release notes. NVIDIA's pages were not opened directly.
- Several sources note that new CUDA 12.9+ build defaults may leave out Pascal; when building llama.cpp yourself, set CMAKE_CUDA_ARCHITECTURES to include 61. One blog claims llama.cpp still publishes a Windows CUDA 12.x binary; not verified.
- Not covered: how long NVIDIA ships security fixes for the R580 branch on Windows.

## How to use

When choosing an inference engine or build for the PC, check that it offers a CUDA 12.x build with sm_61, or a Vulkan backend. Do not install a 590+ driver. Re-check before the PC migration (Phase 4).

## History

- 2026-12-07: verified (medium) during T-0001
- 2026-12-07: researched and checked in the same cloud session (no independent checker yet; owner spot-check welcome)
