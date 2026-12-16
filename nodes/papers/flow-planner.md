---
id: paper/flow-planner
type: paper
title: "Flow Matching-Based Autonomous Driving Planning with Advanced Interactive Behavior Modeling"
date: "2025-10-13"
venue: "NeurIPS 2025"
arxiv_id: "2510.11083"
url: "https://arxiv.org/abs/2510.11083"
code_url: "https://github.com/DiffusionAD/Flow-Planner"
authors: ["Tianyi Tan", "Yinan Zheng", "Ruiming Liang", "Zexu Wang", "Kexin Zheng", "Jinliang Zheng", "Jianxiong Li", "Xianyuan Zhan", "Jingjing Liu"]
stage: [mid-training]
paradigm: [diffusion-policy, imitation-learning]
read_status: deep-read
tags: [neurips-2025, flow-matching, interactive-planning, classifier-free-guidance, trajectory-tokenization, nuplan, interplan]
summary: "Combines overlapping trajectory segment tokenization, scale-adaptive heterogeneous spatiotemporal fusion, and agent-masked classifier-free guidance in a 4-step optimal-transport flow-matching planner—becoming the first pure learning-based planner without rule refinement to exceed 90 on nuPlan Val14 (90.43 NR) and jumping +8.92 points on interactive interPlan."
edges:
  uses_technique:
    - technique/flow-matching-e2e-driving
    - technique/vectorized-scene-planning
  implements_practice:
    - practice/closed-loop-eval-harness
  addresses_failure_mode:
    - failure_mode/mode-collapse
    - failure_mode/causal-confusion
    - failure_mode/open-loop-closed-loop-gap
  evaluated_on:
    - target: benchmark/nuplan
      metrics: { Val14_NR: 90.43, Val14_R: 83.31, Test14_hard_NR: 76.47, Test14_hard_R: 70.42, Test14_NR: 89.88, Test14_R: 82.93, Val14_NR_refine: 94.31, interPlan_overall: 61.82 }
---

## Core Idea
Pure imitation-learning planners struggle in dense multi-agent traffic because (1) compressing an entire trajectory into a single token loses fine-grained temporal interaction cues while per-step autoregression compounds errors; (2) vanilla Transformers poorly fuse heterogeneous static lanes and dynamic agents across varying distances; and (3) scarce interactive demonstrations bias policies toward either ignoring neighbors or overreacting conservatively. **Flow Planner** solves all three via **overlapping fine-grained trajectory tokenization**, **scale-adaptive spatiotemporal attention with modality-specific adaLN/FFNs**, and **neighbor-masked classifier-free guidance (CFG)** over a 4-step Conditional Optimal Transport flow-matching ODE.

## Pre / Mid / Post-Training Breakdown
- **Vectorized Scene Encoding**: Encodes 32 neighboring agents (21 past timesteps, 11-D states), 70 lane polylines (20 points x 12-D), 25 navigation lanes, and static objects via separate MLP-Mixer encoders (3 encoder blocks, hidden dim 192) in ego-centric coordinates with quintic-polynomial state-perturbation augmentation.
- **Mid-training (Tokenized Spatiotemporal Flow Matching)**:
  - **Fine-Grained Trajectory Tokenization**: Splits the 80-step noised trajectory into overlapping segments (`L_seg = 20`, `L_overlap = 10`) embedded by a shared MLP + sinusoidal positional encodings, trained with an overlap consistency penalty `L = L_flow + alpha * L_consist` so segments stay kinematically smooth without over-compressing interactions.
  - **Interaction-Enhanced Spatiotemporal Fusion**: Projects lanes, neighbors, and ego tokens into a shared space via **separate adaLN** modules, applies **scale-adaptive self-attention** (`Softmax(Q K^T / sqrt(d) - lambda * D) V`, where `lambda` is a learned per-token receptive scaler over pairwise Euclidean distance `D`), then splits tokens back through **modality-specific adaLN + FFN** across 4 decoder blocks (dim 256, 8 heads).
  - **Agent-Masked Classifier-Free Guidance**: Trains with Bernoulli masking specifically on **neighboring vehicle conditions** using direct x-prediction (`L_flow`) along the Conditional OT path; at inference, reweights `v~_t = (1 - w) v_t(tau_t, t) + w v_t(tau_t, t | C)` with a **4-step second-order midpoint ODE solver** and averages overlapping segment predictions.

## Engineering Takeaways & Limitations
- **Breaks 90 on nuPlan without priors or rule refinement**: Achieves **90.43 NR / 83.31 R** on Val14, **76.47 NR / 70.42 R** on Test14-hard, and **89.88 NR / 82.93 R** on Test14 (first pure learning-based planner without handcrafted refinement to cross 90 on Val14), and reaches **94.31 NR / 92.38 R** on Val14 when paired with post-processing refinement.
- **Massive OOD interactive gains on interPlan**: Reaches **61.82** overall on 335 reactive interPlan scenarios (**+8.92** over Diffusion Planner's 52.90), including **72.96** on Nudge Around (crashing/blocked vehicles) and **43.57** on Jaywalk (vs. 26.20 Diffusion Planner / 25.48 PLUTO). On Val14 interactive subsets, it improves starting right turns (+5.13 over Diffusion Planner) and left turns (+2.64).
- **Synergy of separate adaLN/FFN + CFG**: Ablations show scale-adaptive attention alone yields modest gains (44.14 -> 46.25 interPlan), but pairing it with separate modality adaLN/FFNs jumps interPlan to **58.22** (+11.97), and adding neighbor-masked CFG pushes it to **61.82** (Val14 90.43).
- **Limitations**: Operates on processed vectorized perception rather than raw camera/LiDAR sensors, still lags rule-refined hybrid planners in reactive closed-loop collision safety without post-processing (83.31 vs. 92.38 R on Val14), and requires careful tuning of the CFG scale `w` to avoid velocity-norm drift along the ODE path.

## Graph Links
- Techniques: [[flow-matching-e2e-driving]], [[vectorized-scene-planning]]
- Practice: [[closed-loop-eval-harness]]
- Failure Modes: [[mode-collapse]], [[causal-confusion]], [[open-loop-closed-loop-gap]]
- Benchmark: [[nuplan]]
