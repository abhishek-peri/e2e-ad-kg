---
id: paper/kesai-carl
type: paper
title: "CaRL: Learning Scalable Planning Policies with Simple Rewards"
date: "2025-04-24"
venue: "CoRL 2025"
arxiv_id: "2504.17838"
url: "https://arxiv.org/abs/2504.17838"
code_url: "https://github.com/autonomousvision/CaRL"
authors: ["Bernhard Jaeger", "Daniel Dauner", "Jens Beißwenger", "Simon Gerstenecker", "Kashyap Chitta", "Andreas Geiger"]
stage: [post-training]
paradigm: [rl-e2e]
eng_area: [simulation, training-infra, eval-harness]
read_status: deep-read
tags: [corl-2025, ppo, reward-design, route-completion, scalable-rl, dd-ppo, carla, nuplan, privileged-planning]
summary: "Shows that complex additive driving rewards break PPO scalability at large mini-batch sizes, and introduces CaRL—a single finite route-completion reward with multiplicative soft penalties and hard episode termination—scaling DD-PPO to 300M CARLA and 500M nuPlan samples for SOTA learning-based planning."
edges:
  uses_technique: [technique/closed-loop-rl-post-training]
  implements_practice: [practice/closed-loop-eval-harness]
  addresses_failure_mode: [failure_mode/causal-confusion, failure_mode/open-loop-closed-loop-gap, failure_mode/inference-latency-bottleneck]
  authored_by_org: [org/kesai]
  related_to: [blog/kesai-opengigaflow, paper/gigapixel-self-play, paper/travl-waabi]
---

## Core Idea
Prior RL planners for autonomous driving rely on complex, densely shaped additive rewards (summing speed, position, orientation, and rule-based planner hints), which introduce reward-hacking loopholes (such as waiting at green lights to farm zero-speed red-light rewards) and cause PPO to collapse into degenerate local minima when scaling mini-batch sizes. **CaRL (CoRL 2025)** replaces dense additive shaping with a single finite, metric-aligned reward: **Route Completion (`RC_t`)** multiplied by soft constraint factors (`p_t in [0, 1]`), with hard infractions terminating the episode (`r_t = RC_t * prod(p_t) - T`). Combined with Atari PPO hyperparameters (15 off-policy steps instead of Roach's 959) and DD-PPO distributed parallelism, CaRL unlocks large-batch RL scaling up to **300M samples in CARLA** and **500M samples in nuPlan** on a single 8-GPU node.

## Pre / Mid / Post-Training Breakdown
- **Simulator & PPO Infrastructure Optimization**: Eliminates CARLA Leaderboard 2.0's 60 s reset bottleneck by specializing simulator instances per town and precomputing A* routes. Swapping Roach's CARLA PPO config (`lr = 1e-5`, 959 off-policy steps) for the Atari PPO config (`lr = 2.5e-4`, 15 off-policy steps, normalized advantage, clipped value loss) cuts 10M-sample training time from 32 h to 22 h while raising Driving Score from `22 +/- 14` to `33 +/- 10`; evaluating the Beta action distribution's **mean** rather than its **mode** further raises DS to `34 +/- 7` with lower variance.
- **Simple Multiplicative Reward & Large-Batch DD-PPO Post-Training**: Optimizes `r_t = RC_t * prod(p_t) - T` (`T = 1` for collisions and red lights, `T = 0` otherwise; finite total RC = 100 prevents reward farming; nuPlan's fixed 15 s rollout adds a small constant survival bonus). Because there are no conflicting additive terms, scaling mini-batch size to `16,384` via DD-PPO across 128 parallel CARLA envs (8x A100 40GB, 1 week) or 512-1,024 nuPlan envs drives smooth monotonic gains on a compact 2M-parameter BEV CNN.

## Key Ablations & Metrics
- **Reward vs. Mini-Batch Scaling Reversal (CARLA longest6 v2, Table 3)**:
  - *Roach complex additive reward*: `34 +/- 7` DS at mini-batch 256 -> **collapses to `2 +/- 2` DS** at mini-batch 1024 (stuck in "never drive" local minimum).
  - *CaRL simple RC reward*: `21 +/- 11` DS at mini-batch 256 -> **jumps to `38 +/- 3` DS** at mini-batch 1024 (outperforming Roach by +4 DS with less than half the seed variance).
- **Data & Batch Scaling (Table 4)**: Scaling CaRL from 10M samples (mini-batch 1024) to 300M samples (mini-batch 16,384) lifts longest6 v2 DS by **+33 points** (`31 +/- 7` -> **`64 +/- 2` DS**, RC `63% -> 82%`).
- **CARLA longest6 v2 System Comparison (Table 5)**: CaRL (**`64 +/- 2` DS**, 8 ms) dramatically beats prior RL planners **Roach** (`22 +/- 14` DS, 7 ms) and world-model **Think2Drive** (`7 +/- 1` DS, 6 ms), edges out IL **PlanT** (`62 +/- 2` DS, 18 ms), and runs 2x faster than scenario-aware rule-based **PDM-Lite** (`73` DS, 18 ms) while driving 31% faster (`16.4` vs `12.5` km/h, 4.5x fewer min-speed infractions).
- **nuPlan Val14 Closed-Loop Comparison (Table 6)**: Trained on 500M samples, CaRL achieves **`91.3` non-reactive CLS** and **`90.6` reactive CLS** in **14 ms** (7-17x faster than baselines), beating all learning-based planners including **Diffusion Planner** (`89.6` NR / `82.7` R, 138 ms) and **PlanTF** (`84.6` NR / `76.1` R, 107 ms) without suffering the reactive-traffic drop of IL models.

## Engineering Takeaways & Limitations
- **Specify *What*, Not *How***: Dense rule-guided rewards ease early credit assignment at tiny batch sizes (`256`) but poison optimization at scale; sparse metric-aligned multiplicative rewards appear weak at small batch sizes yet dominate once mini-batches and parallel rollouts scale up.
- **Avoid Excessive Off-Policy Drift in PPO**: Running 959 off-policy gradient steps per rollout forced Roach to use a 25x smaller learning rate and still hurt final performance and variance.
- **Limitations**: Operates on privileged ground-truth BEV perception (sim-to-real and sensor-to-action transfer left to follow-ups like OpenGigaflow distillation), targets urban speeds up to 80 km/h (excluding highway off-ramp generalization, a noted failure mode), uses wide CARLA comfort bounds lacking human references, and evaluates Level-4 in-town splits rather than held-out Level-5 towns.

## Graph Links
- Organization: [[kesai]]
- Techniques: [[closed-loop-rl-post-training]]
- Practices: [[closed-loop-eval-harness]]
- Addresses: [[causal-confusion]], [[open-loop-closed-loop-gap]], [[inference-latency-bottleneck]]
- Related: [[kesai-opengigaflow]], [[gigapixel-self-play]], [[travl-waabi]]
