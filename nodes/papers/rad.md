---
id: paper/rad
type: paper
title: "RAD: Training an End-to-End Autonomous Driving Policy via Reinforcement Learning in a 3DGS World Model"
date: "2025-02-18"
venue: "arXiv 2025"
arxiv_id: "2502.13144"
url: "https://arxiv.org/abs/2502.13144"
code_url: "https://github.com/hustvl/RAD"
stage: [post-training]
paradigm: [rl-e2e, world-model]
read_status: skimmed
tags: [3dgs, ppo, closed-loop-rl, post-training, recovery-behavior]
summary: "Post-trains an IL-initialized E2E driving policy with PPO inside a photorealistic 3D Gaussian Splatting simulator, significantly cutting closed-loop collision rates over pure IL."
edges:
  builds_on: [paper/vad]
  uses_technique: [technique/closed-loop-rl-post-training, technique/world-model-pretraining]
  addresses_failure_mode: [failure_mode/causal-confusion, failure_mode/open-loop-closed-loop-gap]
  authored_by_org: [org/horizon-robotics]
---

## Core Idea
Bridges the imitation-learning ceiling by placing an IL-pretrained E2E driving policy inside a photorealistic **3D Gaussian Splatting (3DGS)** closed-loop environment reconstructed from real driving logs. Runs online RL (PPO) with dense safety, lane-keeping, and progress rewards so the policy learns out-of-distribution recovery behaviors that never appear in expert logs.

## Pre / Mid / Post-Training Breakdown
- **Pre/Mid-training**: Standard perception pre-training + imitation learning (IL) warm-start of an E2E policy (following the `[[vad]]` lineage).
- **Post-training**: Closed-loop RL (PPO) inside 3DGS neural environments with adversarial/perturbed initial states and decomposed reward functions (dynamic collision, static collision, off-road, heading/progress, plus KL/IL regularization to preserve human-like driving style).

## Engineering Takeaways & Limitations
- IL warm-start + KL anchor regularization is essential; training E2E vision policies from scratch with RL is sample-inefficient and yields jerky, unnatural control.
- 3DGS rendering fidelity degrades under extreme ego deviations far from recorded camera trajectories—requiring careful rollout bounds or hybrid generative-video world models.

## Graph Links
- Builds on [[vad]]
- Techniques: [[closed-loop-rl-post-training]], [[world-model-pretraining]]
- Mitigates [[causal-confusion]], [[open-loop-closed-loop-gap]]
