---
id: paper/safedrivevla
type: paper
title: "SafeDriveVLA: Navigation-Conditioned World Model Dreaming for Conflict-Aware End-to-End Autonomous Driving"
date: "2026-10-14"
venue: "CoRL 2026"
arxiv_id: "2610.20609"
url: "https://arxiv.org/abs/2610.20609"
stage: [mid-training, post-training]
paradigm: [vla, world-model]
read_status: skimmed
tags: [corl-2026, vla, safety-alignment, conflict-awareness, world-model-dreaming]
summary: "Introduces navigation-conditioned world-model dreaming so driving VLAs detect and reject unsafe or adversarial free-form natural-language user instructions before executing them."
edges:
  uses_technique: [technique/vla-cot-adaptation, technique/latent-world-action-reasoning, technique/generative-adversarial-sim-rl]
  addresses_failure_mode: [failure_mode/reasoning-planning-disconnect, failure_mode/long-tail-data-scarcity]
---

## Core Idea
Vision-Language-Action (VLA) models are gaining attention in autonomous driving, inheriting commonsense priors from large language models (LLMs) and widening the navigation interface from a fixed command set to free-form natural-language instructions. However, this open-ended interface exposes a new vulnerability surface: an inattentive driver may issue instructions that are unsafe given the current scene, and a malicious user may issue dangerous ones on purpose. We present the first benchmark suite that evaluates navigation following and conflict awareness together, along with adversarial robustness. Existing VLAs fall short on both: SimLingo completes no language-instructed lane change in closed loop, and all models degrade sharply under conflicting signals. We propose SafeDriveVLA, the first driving VLA that (1) explicitly predicts a three-level navigation-compliance mode to decouple conflict reasoning from action generation, and (2) uses navigation-conditioned world model dreaming to inform this prediction. Unlike prior world models that roll out expert or planned actions, ours dreams of strictly following the navigation signal, showing when following is safe. SafeDriveVLA reaches 88.16 Driving Score (DS) and 68.64% Success Rate (SR) on Bench2Drive, lifts closed-loop language following by 49.3% and reduces collisions under unsafe instructions from 60 to 38 compared to the best SimLingo variant. Video demonstrations are available on our project page.

## Pre / Mid / Post-Training Breakdown
- **Mid-training / World Dreaming**: Conditions a world model on natural-language navigation commands to imagine consequences before committing to trajectories.
- **Safety Benchmark**: Evaluates instruction-following alongside conflict awareness and adversarial command robustness.

## Engineering Takeaways & Limitations
- Surfaces a critical new VLA safety surface: open-ended language navigation allows dangerous/adversarial driver prompts that naive VLAs blindly obey.
- Consequence-grounded dreaming lets the policy override unsafe language instructions using physical foresight.

## Graph Links
- Connected nodes: [[generative-adversarial-sim-rl]], [[latent-world-action-reasoning]], [[long-tail-data-scarcity]], [[reasoning-planning-disconnect]], [[vla-cot-adaptation]]
