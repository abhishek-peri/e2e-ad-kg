---
id: paper/ad-r1
type: paper
title: "AD-R1: Closed-Loop Reinforcement Learning for End-to-End Autonomous Driving with Impartial World Models"
date: "2025-11-25"
venue: "arXiv 2025"
arxiv_id: "2511.20325"
url: "https://arxiv.org/abs/2511.20325"
stage: [post-training]
paradigm: [rl-e2e, world-model, diffusion-policy]
read_status: deep-read
tags: [impartial-world-model, optimistic-bias, counterfactual-synthesis, 4d-occupancy, grpo, navsim]
summary: "Diagnoses 'optimistic bias' in driving world models trained solely on safe logs, builds an Impartial 4D Occupancy World Model via Counterfactual Synthesis and causal-fidelity losses, and uses it as an offline GRPO critic to boost NAVSIM PDMS by +1.7%."
edges:
  builds_on: [paper/diffusiondrive, paper/rad]
  uses_technique: [technique/agentic-self-improvement-harness, technique/closed-loop-rl-post-training, technique/world-model-pretraining, technique/4d-occupancy-bev-pretraining]
  implements_practice: [practice/agentic-closed-loop-flywheel, practice/closed-loop-eval-harness]
  addresses_failure_mode: [failure_mode/causal-confusion, failure_mode/long-tail-data-scarcity, failure_mode/open-loop-closed-loop-gap, failure_mode/sim-to-real-visual-gap]
  evaluated_on: [benchmark/navsim, benchmark/nuscenes]
  compares_against: [paper/diffusiondrive, paper/hydra-mdp, paper/uniad]
---

## Core Idea
Closed-loop RL inside learned world models fails because world models trained exclusively on safe expert logs exhibit **optimistic bias**: when conditioned on an unsafe ego trajectory, they hallucinate an implausibly safe future (e.g., erasing obstacles or turning grass into asphalt) rather than predicting collisions. **AD-R1** quantifies this flaw on a new **Risk Foreseeing Benchmark (RFB)** and trains an **Impartial World Model (IWM)** in 4D semantic occupancy space (`I2-World` backbone) using **Counterfactual Synthesis** (a 20% synthetic failure curriculum of off-road drifts, static-obstacle penetrations, and dynamic collisions) plus **Trajectory-Aware Gating (TAG)** and an **Ego-Trajectory Fidelity Loss**. Integrated as an offline internal critic with **GRPO + BC regularization** and physically grounded 4D volumetric rewards, AD-R1 refines pretrained policies plug-and-play without external graphics simulators.

## Pre / Mid / Post-Training Breakdown
- **World-Model Pre/Mid-Training (Impartial World Model)**: Builds on `I2-Scene Tokenizer` + `I2-Former` over 4D occupancy grids trained on an 80:20 mix of real nuScenes clips and Counterfactual Synthesis failures (rigid-body voxel warping along smooth failure trajectories). TAG modulates scene features along the rasterized ego path while `L_fidelity` penalizes L2 ego-voxel center drift so the world model predicts consequences faithfully instead of swerving away.
- **RL Post-Training (Offline Imagination GRPO)**: Samples `G` candidate trajectories from a pretrained diffusion/VLA planner, rolls out 4D occupancy futures inside the frozen IWM, scores them with dense 4D rewards (Volumetric Collision IoU `VC-IoU`, off-road/sidewalk footprint, 3D vertical clearance bubble, drivable-surface Z-variance stability, progress, velocity), and updates the policy via group-standardized GRPO plus BC anchoring (`L_RL + lambda * L_BC`).

## Engineering Takeaways & Limitations
- **An optimistic world model actively harms RL**: Post-training `DiffusionDrive` (88.1 PDMS) with standard `I2-World` drops NAVSIM PDMS to **85.3 (-2.8)**, whereas AD-R1's full IWM + 4D rewards raises it to **89.8 (+1.7)** (and adds +1.1% on `RecogDrive`). On RFB, IWM lifts `f-IoU` from 21.44 to **45.91** and `G-IoU` from 30.91% to **40.21%**.
- **Failure-ratio sweet spot**: An 80:20 real-to-counterfactual split outperforms both 90:10 (88.2 PDMS) and 50:50 (87.4 PDMS, which distorts nominal dynamics).
- **Limitations**: Counterfactual Synthesis currently relies on ground-truth 3D annotations (nuScenes) for scene decomposition and assumes linear/constant-velocity motion for non-reactive dynamic targets during rigid-body voxel warping.

## Graph Links
- Builds on [[diffusiondrive]], [[rad]]
- Techniques: [[agentic-self-improvement-harness]], [[closed-loop-rl-post-training]], [[world-model-pretraining]], [[4d-occupancy-bev-pretraining]]
- Practices: [[agentic-closed-loop-flywheel]], [[closed-loop-eval-harness]]
- Mitigates: [[causal-confusion]], [[long-tail-data-scarcity]], [[open-loop-closed-loop-gap]], [[sim-to-real-visual-gap]]
- Benchmarks & Baselines: [[navsim]], [[nuscenes]], [[hydra-mdp]], [[uniad]]
