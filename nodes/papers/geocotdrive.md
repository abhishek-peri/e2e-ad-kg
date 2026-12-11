---
id: paper/geocotdrive
type: paper
title: "Explicit Geometric Chain-of-Thought for Vision-Language-Action in Autonomous Driving"
date: "2026-10-07"
venue: "NeurIPS 2026"
arxiv_id: "2610.10390"
url: "https://arxiv.org/abs/2610.10390"
code_url: "https://github.com/TabGuigui/GeoCoTDrive"
stage: [mid-training]
paradigm: [vla]
read_status: skimmed
tags: [neurips-2026, geometric-cot, 3d-priors, vla, spatial-grounding]
summary: "Proposes an explicit geometric Chain-of-Thought ('think in 2D first, drive with dedicated 3D priors') that grounds decision-critical 2D regions and retrieves localized 3D geometric priors for VLA planning."
edges:
  uses_technique: [technique/vla-cot-adaptation]
  addresses_failure_mode: [failure_mode/reasoning-planning-disconnect]
---

## Core Idea
Vision-language-action~(VLA) models have emerged as a promising paradigm for autonomous driving. However, existing VLA models still suffer from a fundamental mismatch: driving actions require precise 3D geometric cues, while visual-language understanding and reasoning are largely conducted in a 2D semantic space. In this paper, we propose GeoCoTDrive, an explicit geometric chain-of-thought framework that grounds geometry in a planning-oriented manner. GeoCoTDrive follows a think with 2D first, drive with dedicated 3D priors paradigm. It first grounds 2D regions corresponding to decision-critical cues, and then retrieves localized 3D priors by sampling features from a geometric foundation model within the grounded regions. These localized geometric features are interleaved into the autoregressive context to support the trajectory generation. To supervise this process, we introduce planning-relevant grounding, a new region-level grounding task that focuses on local spatial cues directly affecting ego planning decisions, and construct the PlanningGrounding dataset to endow VLAs with planning-oriented grounding capability. Experiments across multiple end-to-end autonomous driving benchmarks show that GeoCoTDrive consistently improves safety-critical planning performance, demonstrating the effectiveness of the explicit geometric chain-of-thought process for VLA-based planning.

## Pre / Mid / Post-Training Breakdown
- **Mid-training (2D-to-3D GeoCoT)**: Grounds critical 2D semantic cues first, then retrieves localized 3D geometric priors directly tied to those decision-critical regions before trajectory output.

## Engineering Takeaways & Limitations
- Tackles the 2D semantic vs. 3D physical action mismatch in driving VLAs without throwing away pretrained 2D VLM strengths.

## Graph Links
- Connected nodes: [[reasoning-planning-disconnect]], [[vla-cot-adaptation]]
