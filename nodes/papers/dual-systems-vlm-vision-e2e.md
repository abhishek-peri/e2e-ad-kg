---
id: paper/dual-systems-vlm-vision-e2e
type: paper
title: "From Representational Complementarity to Dual Systems: Synergizing VLM and Vision-Only Backbones for End-to-End Driving"
date: "2026-02-11"
venue: "NeurIPS 2026"
arxiv_id: "2602.10719"
url: "https://arxiv.org/abs/2602.10719"
stage: [mid-training, post-training]
paradigm: [dual-system, vla, diffusion-policy]
read_status: skimmed
tags: [neurips-2026, dual-system, representation-analysis, vlm-vs-vision, cka]
summary: "Controlled study comparing VLM backbones (InternVL3, Qwen3VL) vs. vision-only encoders (ResNet, ViT, EVA-CLIP) under a fixed diffusion planner, motivating dual-system synergy via complementary representations."
edges:
  uses_technique: [technique/dual-system-async-inference, technique/truncated-diffusion-planning]
  addresses_failure_mode: [failure_mode/inference-latency-bottleneck, failure_mode/reasoning-planning-disconnect]
---

## Core Idea
Vision-Language-Action (VLA) driving augments end-to-end (E2E) planning with language-enabled visual backbones, but how VLM representations differ from vision-only encoders after policy learning, and whether such differences matter for planning, remains unclear. Under a unified VLM-hidden + diffusion-policy paradigm, we compare multiple VLM families/scales (InternVL3 and Qwen3VL) with standard vision-only encoders (ResNet, ViT, and EVA-CLIP) while keeping the downstream planner fixed. We study representation, behavior, and system design. CKA/CCA and Shared--Unique SAE show that policy learning enlarges a common decision subspace, but both branches retain non-transferable residual factors. We further replicate this shared-plus-unique representation pattern on nuPlan using the AsyncDrive planning stack. Latent-intervention policies and scenario-level analysis further show that these residuals are behaviorally meaningful: vision-only encoders are stronger in simple geometry-dominant scenes, whereas VLMs are more effective in semantically complex and interaction-heavy long-tail cases. The two branches also exhibit distinct progress--braking and path-choice tendencies, and an oracle best-of-two VLM+ViT selector reaches 93.58 PDMS on NAVSIM. We convert this complementarity into two lightweight systems: HybridDriveVLA, which selects from a compact cross-model candidate set using a learned trajectory scorer and improves PDMS from 90.80 to 92.10, and DualDriveVLA, a fast--slow variant that invokes the VLM in only 15% of scenarios, achieving 91.00 PDMS with about $1.9\times$ lower latency than the VLM baseline. Code will be available at https://github.com/WilliamXuanYu/HybridDriveVLA.

## Pre / Mid / Post-Training Breakdown
- **Representation Analysis (CKA/CCA & Shared-Unique SAE)**: Shows policy learning expands a shared decision subspace while both VLM and vision-only encoders retain complementary unique features.
- **System Design**: Translates representational complementarity into practical dual-system E2E driving architectures.

## Engineering Takeaways & Limitations
- Gives empirical grounding for why hybrid/dual-system stacks (combining fast vision-only encoders with semantic VLMs) outperform either branch alone.

## Graph Links
- Connected nodes: [[dual-system-async-inference]], [[inference-latency-bottleneck]], [[reasoning-planning-disconnect]], [[truncated-diffusion-planning]]
