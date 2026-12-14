---
id: paper/td-srft-takeovers
type: paper
title: "Learning from Expert Takeovers: Adaptive Single-Stage Post-Training for Closed-Loop Autonomous Driving"
date: "2026-12-11"
venue: "arXiv 2026"
arxiv_id: "2612.17955"
url: "https://arxiv.org/abs/2612.17955"
stage: [post-training]
paradigm: [vla, rl-e2e, imitation-learning]
read_status: deep-read
tags: [expert-takeovers, single-stage-post-training, coda, grpo, bench2drive, longest6-v2, iterative-curriculum]
summary: "Unifies expert-anchored SFT and pseudo-simulation GRPO into a single-stage takeover post-training framework (TD-SRFT) regulated by Competence-Aware Optimization and Data Adaptation (CODA), reaching 91.41 DS / 77.78% SR VLA SOTA on Bench2Drive."
edges:
  uses_technique: [technique/agentic-self-improvement-harness, technique/closed-loop-rl-post-training, technique/vla-cot-adaptation]
  implements_practice: [practice/agentic-closed-loop-flywheel, practice/shadow-mode-data-engine, practice/closed-loop-eval-harness]
  addresses_failure_mode: [failure_mode/causal-confusion, failure_mode/long-tail-data-scarcity, failure_mode/open-loop-closed-loop-gap]
  evaluated_on: [benchmark/bench2drive]
  compares_against: [paper/diffusiondrive, paper/uniad, paper/vad]
---

## Core Idea
Expert takeovers during closed-loop rollouts capture high-value safety-critical failures without unsafe trial-and-error, but prior post-training pipelines either lack exploration (DPO/SFT-only) or suffer from high compute cost and fragile checkpoint sensitivity in two-stage `SFT -> RL`. **TD-SRFT** introduces a multi-policy-compatible takeover collector (5-second `PDM-Lite` recovery windows triggered by collision risk, stall/over-braking, unsafe following, unsafe lane change, and obstacle-detour diagnostics) paired with **single-stage joint SFT + pseudo-simulation GRPO** regulated by **CODA** (Competence-Aware Optimization and Data Adaptation). CODA combines a sample-level RL gate (suppressing noisy RL updates when rollouts lack diversity or cannot reach the expert) with periodic scenario-level adaptive sampling over a stratified diagnostic probe set, forming a multi-round iterative curriculum over residual failures.

## Pre / Mid / Post-Training Breakdown
- **Pre/Mid-Training**: Starts from any pretrained Vision-Action (`TFv5`) or Vision-Language-Action (`SimLingo`) driving policy with no architectural modifications.
- **Post-Training (Iterative Takeover Collection + Single-Stage TD-SRFT)**:
  1. **Policy-Conditioned Takeover Mining**: Deploys the current policy with privileged safety triggers; 1 round yields just 52,716 frames (4.7% of pre-training data), with 70.0% concentrated in the policy's top-3 failure categories (vs 31.7% in pre-training).
  2. **Joint SFT + Pseudo-Sim GRPO**: Applies expert-anchored SmoothL1 (+ VLA language NLL) on every sample while sampling `K=8` stochastic candidates evaluated in a fast vector-space kinematic pseudo-simulator with KL-regularized group-relative RL.
  3. **CODA Regulation**: Activates RL only when `sigma_i > delta_R`, trajectory spread `D_i > delta_D`, best-of-`K` ADE `< delta_tau`, and VLA semantic match `>= delta_L`, while dynamically upsampling underperforming semantic scenario groups every 500 steps.

## Engineering Takeaways & Limitations
- **Single-stage CODA beats sequential SFT->RL in both score and compute**: In one round on `SimLingo`, TD-SRFT reaches **89.94 DS** in 146.93 H20 GPU-hours, beating the best two-stage `SFT -> RL` checkpoint by **+0.96 DS** while cutting compute by **15.1%** (26.14 GPU-hours) and eliminating checkpoint-selection sensitivity.
- **Strong cross-architecture and long-horizon gains**: Over 4 iterative rounds on Bench2Drive, `SimLingo + TD-SRFT` reaches **91.41 DS / 77.78% SR / 74.62% Mean Ability** (new VLA SOTA) and boosts `Longest6 v2` from 29 DS / 65% RC to **36 DS / 76% RC**. On VA policy `TFv5`, TD-SRFT adds **+5.97 DS** (79.04 -> 85.01).
- **Limitations**: Relies on a privileged rule-based `PDM-Lite` expert inside CARLA, and the lightweight pseudo-simulator uses non-reactive log-replay for surrounding agents, which can bias candidate trajectory rewards under aggressive maneuvers.

## Graph Links
- Techniques: [[agentic-self-improvement-harness]], [[closed-loop-rl-post-training]], [[vla-cot-adaptation]]
- Practices: [[agentic-closed-loop-flywheel]], [[shadow-mode-data-engine]], [[closed-loop-eval-harness]]
- Mitigates: [[causal-confusion]], [[long-tail-data-scarcity]], [[open-loop-closed-loop-gap]]
- Benchmarks & Baselines: [[bench2drive]], [[diffusiondrive]], [[uniad]], [[vad]]
