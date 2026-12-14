---
id: paper/minddrive
type: paper
title: "MindDrive: A Vision-Language-Action Model for Autonomous Driving via Online Reinforcement Learning"
date: "2025-12-15"
venue: "ECCV 2026"
arxiv_id: "2512.13636"
url: "https://arxiv.org/abs/2512.13636"
stage: [mid-training, post-training]
paradigm: [vla, rl-e2e]
read_status: deep-read
tags: [eccv-2026, online-rl, vla, dual-lora, meta-actions, ppo-kl, bench2drive]
summary: "First VLA driving framework trained with online closed-loop RL in CARLA: decouples one shared LLM into LoRA Decision and Action Experts so PPO explores compact discrete linguistic meta-actions while preserving human-like continuous trajectories, reaching 80.59 DS / 58.26% SR on Bench2Drive."
edges:
  uses_technique: [technique/agentic-self-improvement-harness, technique/closed-loop-rl-post-training, technique/vla-cot-adaptation]
  implements_practice: [practice/agentic-closed-loop-flywheel, practice/closed-loop-eval-harness]
  addresses_failure_mode: [failure_mode/causal-confusion, failure_mode/reasoning-planning-disconnect, failure_mode/open-loop-closed-loop-gap]
  evaluated_on: [benchmark/bench2drive]
  authored_by_org: [org/xiaomi-mlab]
  compares_against: [paper/uniad, paper/vad]
---

## Core Idea
Applying online reinforcement learning directly to Vision-Language-Action (VLA) driving policies fails because exploration in high-dimensional continuous waypoint spaces is prohibitively inefficient, while offline RL cannot adapt through interactive trial-and-error. **MindDrive** resolves this by splitting a single base LLM (`Qwen2-0.5B` or `Qwen2.5-3B`) into two LoRA-specialized roles: a **Decision Expert** (`pi_d`) that reasons over scenes to choose from a compact discrete set of linguistic meta-actions (7 speed + 6 path meta-actions), and an **Action Expert** (`pi_g`) with a VAE-GRU decoder that maps those meta-actions into continuous speed and path trajectories. Online PPO then propagates sparse closed-loop trajectory outcomes (`+1` goal / `-1` infraction) directly back into the Decision Expert's discrete language space while caching visual state embeddings for fast, large-batch updates.

## Pre / Mid / Post-Training Breakdown
- **Stage 1 — Imitation Learning (Language-Action Mapping)**: Jointly trains the shared `EVA-02-L` vision encoder and both LoRA experts on `Chat-B2D` reasoning data + filtered one-to-one planning QA pairs (`L_BC + L_CE + L_vae + L_det`). The Action Expert reads special speed and path waypoint tokens and decodes 6 temporal speed waypoints (3s @ 2 Hz) and 20 geometric path waypoints (20m @ 1m) via a VAE-GRU head, establishing human-like trajectory candidates.
- **Stage 2 — Online Closed-Loop RL (Action-Reasoning PPO)**: Deploys 24 parallel CARLA collectors on 44 failed-under-IL routes, caches compact visual state embeddings (avoiding image re-encoding during updates), estimates state values via a shared-LLM + MLP critic head, and optimizes the Decision Expert with sparse binary outcome rewards (`+1` destination, `-1` collision/red-light/off-road/stop-sign) using GAE (`lambda=1.0`) + PPO + KL regularization (`L_ppo + L_V + beta * L_KL`) for 2 epochs.

## Engineering Takeaways & Limitations
- **Compact discrete meta-action RL unlocks lightweight VLAs**: With just a **0.5B LLM**, MindDrive achieves **78.04 DS / 55.09% SR** on Bench2Drive (+2.19 DS / +5.79% SR over IL-only MindDrive, beating offline-RL `RecogDrive` by +6.68 DS / +9.64% SR and matching 7B `ORION` at half the latency: **~540 ms vs ~1106 ms**). Scaling to `Qwen2.5-3B` (`MindDrive-L`) reaches **80.59 DS / 58.26% SR** (+4.81 DS / +7.55% SR over IL-only).
- **KL regularization and early stopping prevent VLA forgetting**: `PPO-KL` beats vanilla PPO by +3.31 DS / +8.36% SR and `PPO-Entropy` by +2.33 DS / +5.85% SR. Performance peaks sharply at **2 online RL epochs** before degrading (78.04 -> 73.69 DS by epoch 5) due to catastrophic forgetting; gains also generalize to unseen Bench2Drive routes (+4.70% SR).
- **Limitations**: Evaluated exclusively in CARLA due to lack of real-world interactive simulators; inability to fork/synchronize identical CARLA states across parallel workers prevented group-relative (GRPO) multi-branch rollouts from identical initial states.

## Graph Links
- Techniques: [[agentic-self-improvement-harness]], [[closed-loop-rl-post-training]], [[vla-cot-adaptation]]
- Practices: [[agentic-closed-loop-flywheel]], [[closed-loop-eval-harness]]
- Mitigates: [[causal-confusion]], [[reasoning-planning-disconnect]], [[open-loop-closed-loop-gap]]
- Benchmarks, Org & Baselines: [[bench2drive]], [[xiaomi-mlab]], [[uniad]], [[vad]]
