---
id: technique/closed-loop-rl-post-training
type: technique
title: "Closed-Loop & World-Model-in-the-Loop RL Post-Training"
stage: [post-training]
paradigm: [rl-e2e, world-model]
tags: [rl, ppo, grpo, dpo, 3dgs, closed-loop, reward-shaping]
summary: "Post-trains an imitation-initialized driving policy via RL (PPO/GRPO/DPO) inside a photorealistic 3DGS or generative world model using safety, progress, and comfort rewards."
edges:
  builds_on: [technique/world-model-pretraining]
  addresses_failure_mode: [failure_mode/causal-confusion, failure_mode/open-loop-closed-loop-gap]
---

## Overview
Breaks the imitation learning ceiling by letting the policy execute closed-loop rollouts inside a photorealistic neural simulator (e.g., 3D Gaussian Splatting or video world model), discovering recovery behaviors and penalizing near-misses/collisions directly via RL rewards.

## Graph Links
- Used in [[rad]]
