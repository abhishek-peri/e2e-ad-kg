---
id: paper/goalflow
type: paper
title: "GoalFlow: Goal-Driven Flow Matching for Multimodal Trajectories Generation in End-to-End Autonomous Driving"
date: "2025-03-07"
venue: "CVPR 2025"
arxiv_id: "2503.05689"
url: "https://arxiv.org/abs/2503.05689"
code_url: "https://github.com/YvanYin/GoalFlow"
authors: ["Zebin Xing", "Xingyu Zhang", "Yang Hu", "Bo Jiang", "Tong He", "Qian Zhang", "Xiaoxiao Long", "Wei Yin"]
stage: [mid-training]
paradigm: [diffusion-policy, modular-e2e]
read_status: deep-read
tags: [cvpr-2025, flow-matching, rectified-flow, goal-conditioned, multimodal-planning, navsim]
summary: "Constrains rectified-flow trajectory generation with a scored dense goal-point vocabulary (distance + drivable-area compliance) and shadow-trajectory fallback, reaching 90.3 PDMS on NAVSIM (88.9 PDMS in a single 10.4 ms denoising step)."
edges:
  builds_on:
    - paper/vad
  uses_technique:
    - technique/flow-matching-e2e-driving
  implements_practice:
    - practice/anchor-vocabulary-trajectory-head
  addresses_failure_mode:
    - failure_mode/mode-collapse
    - failure_mode/inference-latency-bottleneck
  compares_against:
    - paper/uniad
  evaluated_on:
    - target: benchmark/navsim
      metrics: { PDMS: 90.3, PDMS_1step: 88.9, PDMS_oracle_goal: 92.1, NC: 98.4, DAC: 98.3, TTC: 94.6, CF: 100.0, EP: 85.0, Latency_5step_ms: 49.0, Latency_1step_ms: 10.4 }
  authored_by_org:
    - org/horizon-robotics
---

## Core Idea
Unconstrained diffusion planners suffer from high trajectory divergence (requiring HD-map heuristics or costly kinematic rollouts to filter samples) and slow multi-step denoising, while prior E2E planners under-optimize Drivable Area Compliance (DAC). **GoalFlow** splits planning into two tightly coupled stages: (1) a **Goal Point Construction Module** that scores a dense clustered vocabulary of 4096–8192 trajectory endpoints using both **Distance Score** (`delta^dis`) and **Drivable Area Compliance Score** (`delta^dac`, checked via a 4-corner shadow vehicle box); and (2) a **Goal-Driven Rectified Flow Planner** conditioned on the top goal point and BEV features that generates 128–256 multimodal trajectories in 1–5 straight-line ODE steps, paired with a **shadow trajectory** (goal-masked) fallback whenever the goal prediction is unreliable.

## Pre / Mid / Post-Training Breakdown
- **Perception Pre-training**: Adopts TransFuser camera+LiDAR BEV fusion (V2-99 or ResNet-34 image backbone) supervised with auxiliary HD-map cross-entropy (`w_1 = 10.0`), 3D bounding-box classification (`w_2 = 1.0`), and box localization L1 (`w_3 = 10.0`).
- **Mid-training (Goal Scorer + Rectified Flow Decoder)**:
  - **Goal Point Scorer**: Transformer decoder querying `(F_v + F_ego)` against `F_bev` to predict softmax distance scores and binary DAC scores (`L_goal = L_dis + 0.005 L_dac`), selecting `argmax_i (w_1 log delta_i^dis + w_2 log delta_i^dac)`.
  - **Goal-Driven Rectified Flow**: Linearly interpolates `x_t = (1 - t) x_0 + t tau^norm` from Gaussian noise `x_0 ~ N(0, sigma^2 I)` (`sigma = 0.1`) to normalized GT trajectories, training an N-layer attention network with L1 velocity loss (`|v_t - v_hat_t|`) and classifier-free conditioning dropout.
- **Inference & Trajectory Selection**: Samples 128/256 trajectories over nonlinearly rescaled timesteps (`T = 5` default at 49.0 ms, or `T = 1` at 10.4 ms), ranks them by minimax-normalized goal proximity + ego progress (`f(tau_i) = -lambda_1 Phi(f_dis) + lambda_2 Phi(f_pg)`), and falls back to an unconditioned **shadow trajectory** if it deviates sharply from the goal-guided path.

## Engineering Takeaways & Limitations
- **Dramatic DAC & progress jump**: Achieves **90.3 PDMS** on NAVSIM Test (`NC 98.4, DAC 98.3, TTC 94.6, CF 100.0, EP 85.0`), outperforming TransFuser/PARA-Drive (84.0) by +6.3 PDMS, +5.5 DAC, and +5.7 EP. With ground-truth goal endpoints (`GoalFlow†`), PDMS hits **92.1** (approaching Human 94.8), proving goal quality is the primary bottleneck.
- **1-step real-time viability**: Cutting ODE steps from 20 (177.8 ms, 89.9 PDMS) to 5 (49.0 ms, **90.3 PDMS**) or even **1 step** (10.4 ms, **88.9 PDMS**) loses only 1.6% PDMS at 6% of the denoising cost.
- **Sensitive to initial noise variance & backbone scale**: Setting `sigma > 0.1` collapses trajectory smoothness (at `sigma = 0.2`, Comfort drops from 100 to 32.0 and PDMS to 49.0); scaling the V2-99 goal/planner width from 256 to 1024 lifts M2 PDMS from 86.5 to 89.4 (ResNet-34 256/256 yields 85.7).
- **Limitations**: Selects a single top goal point before flow generation (limiting multi-goal branching unless the shadow trajectory triggers), relies on imitation + heuristic goal-distance/progress selection rather than closed-loop simulator rewards or RL, and is validated only on NAVSIM.

## Graph Links
- Builds On: [[vad]]
- Technique: [[flow-matching-e2e-driving]]
- Practice: [[anchor-vocabulary-trajectory-head]]
- Failure Modes: [[mode-collapse]], [[inference-latency-bottleneck]]
- Compared Against: [[uniad]]
- Benchmark: [[navsim]]
- Org: [[horizon-robotics]]
