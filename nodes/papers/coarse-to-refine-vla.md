---
id: paper/coarse-to-refine-vla
type: paper
title: "Coarse-to-Refine: Trajectory Self-Refinement in Single Autoregressive Pass for Driving VLA"
date: "2026-12-03"
venue: "NeurIPS 2026"
arxiv_id: "2612.04922"
url: "https://arxiv.org/abs/2612.04922"
stage: [mid-training, post-training]
paradigm: [vla]
read_status: skimmed
tags: [neurips-2026, vla, self-refinement, single-pass, autoregressive]
summary: "Predicts a coarse trajectory, performs explicit reasoning directly over that draft, and outputs a refined trajectory all within a single autoregressive pass."
edges:
  uses_technique: [technique/vla-cot-adaptation, technique/adaptive-vla-efficiency]
  addresses_failure_mode: [failure_mode/reasoning-planning-disconnect, failure_mode/inference-latency-bottleneck]
---

## Core Idea
Vision-language-action (VLA) models have emerged as a promising paradigm for autonomous driving trajectory planning. While explicit test-time thinking has driven mainstream progress in Large Language Models (LLMs), how to effectively utilize reasoning in driving VLA remains unsettled. We revisit this gap through Coarse-to-Refine (C2R), a trajectory self-refinement framework for driving VLA that completes refinement in a single autoregressive pass. C2R first predicts a coarse trajectory, performs explicit reasoning over it, and then generates a refined trajectory autoregressively. We show that the refinement formulation itself drives Imitation Learning improvement while enabling Reinforcement Learning to utilize reasoning content for further optimization. C2R establishes VLA state-of-the-art performance across standard and challenging benchmarks, achieving 92.1 PDMS on NAVSIM v1, 90.4 EPDMS$^\dagger$ on NAVSIM v2, and 49.6 EPDMS on NavHard. EPDMS$^\dagger$ denotes the bug-fixed EPDMS metric released by the official repository of NAVSIM v2. Code: https://mashiroln.github.io/coarse2refine/ .

## Pre / Mid / Post-Training Breakdown
- **Mid-training / Autoregressive Formulation**: Structures output sequence as `[coarse trajectory -> explicit critique/reasoning -> refined trajectory]` inside one forward pass.
- **Post-training Efficiency**: Eliminates multi-turn inference overhead while anchoring reasoning to a concrete candidate trajectory.

## Engineering Takeaways & Limitations
- Reversing standard `reason -> act` into `coarse act -> reason -> refine` tightly couples language reasoning to geometric trajectory errors.

## Graph Links
- Connected nodes: [[adaptive-vla-efficiency]], [[inference-latency-bottleneck]], [[reasoning-planning-disconnect]], [[vla-cot-adaptation]]
