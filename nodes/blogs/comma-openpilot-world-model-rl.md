---
id: blog/comma-openpilot-world-model-rl
type: blog
title: "comma.ai Engineering: openpilot 0.11.2 — Chestnut-Class ConvNeXt-XL, 4B World Model & TD3 Residual RL"
date: "2026-10-23"
url: "https://blog.comma.ai/0112release/"
authors: ["comma.ai Team"]
stage: [pre-training, mid-training, post-training, full-stack]
paradigm: [world-model, rl-e2e]
eng_area: [simulation, training-infra, distillation-deployment, architecture, eval-harness]
read_status: deep-read
tags: [openpilot, chestnut, convnext-xl, world-model-scaling, td3, residual-rl, resfit, gold-car, edge-gpu]
summary: "Details comma.ai's production jump to chestnut-class driving models (383M-param ConvNeXt-XL, 15x params / 55x FLOPs), a 4B-parameter world model validated by Kaplan-style scaling laws across 10M segments, and 5-step TD3 residual RL post-training deployed to real cars over a custom USB3-to-PCIe GPU bridge."
edges:
  builds_on: [paper/comma-world-model-driving]
  uses_technique: [technique/world-model-pretraining, technique/closed-loop-rl-post-training, technique/agentic-self-improvement-harness]
  documents_practice: [practice/agentic-closed-loop-flywheel, practice/closed-loop-eval-harness, practice/shadow-mode-data-engine]
  addresses_failure_mode: [failure_mode/causal-confusion, failure_mode/open-loop-closed-loop-gap, failure_mode/inference-latency-bottleneck, failure_mode/long-tail-data-scarcity]
  authored_by_org: [org/comma-ai]
  related_to: [blog/comma-ml-bugs-driving, paper/rad]
---

## Problem & Production Context
Deploying end-to-end world-model-trained policies to real consumer vehicles hit two bottlenecks in earlier `openpilot` releases: (1) embedded mobile SoC compute capped the onboard policy at a 26.6M-parameter `fastvit_t12` backbone (`1.69` GFLOPs), limiting hard-braking, stop-sign, and long-tail perception fidelity; and (2) per-step imitation of a world model's reference plan fails to optimize long-horizon outcomes under real-world actuation noise. **`openpilot 0.11.2`** breaks both ceilings simultaneously by shipping **`chestnut`** (an external desktop-GPU bridge), scaling the driving backbone 15x (`ConvNeXt-XL`), scaling the world model to **4B parameters on 10M segments**, and switching on-policy training from step-wise imitation to **5-step TD3 residual reinforcement learning**.

## System / Engineering Pattern
- **Chestnut-Class Driving Policy (15x Parameters, 55x Compute)**:
  - Scales total driving model from **26.60M params / 1.69 GFLOPs** (`0.11.1`: `fastvit_t12` 12.00M + temporal 6.95M + point 7.64M) to **382.91M params / 93.46 GFLOPs** (`0.11.2`: `convnext_xl` 349.28M + temporal 17.26M + residual 12.74M + point 3.62M), trained off-policy on **2.5M segments** (5x increase from 500k) initialized from ImageNetV2-strong pretrained weights.
  - Improves hard-braking probabilities, lead-car deceleration accuracy, and stop-sign braking; paired with an offline-map-assisted desire labeling stack improving recall on turns, exits, and double lane changes.
- **4B-Parameter World Model & Predictive Scaling Law**:
  - Expands the DiT world model from `34` layers / `20` heads / `1280` embd / `2.5M` segments to **`56` layers / `36` heads / `2304` embd / `10.0M` segments**.
  - Fits a Kaplan-style compute scaling law `12.65 * F^(-0.063)` *before* launching the full 4B run, accurately predicting the achieved final loss.
- **Reinforcement Learning Post-Training (`ResFiT` + 5-Step TD3)**:
  - Moves beyond matching the world model's action at every timestep to maximizing cumulative episode reward under lateral/longitudinal actuation noise, allowing strategic short-term deviations from the reference plan to minimize long-term tracking error.
  - Freezes the pretrained base policy `pi_base` and trains a residual temporal policy `pi_res`: `a_t = pi_base(o_t) + tanh(pi_res(o_t, pi_base(o_t)))` using **TD3** with **5-step returns** to curb value-bootstrapping error accumulation, rewarded by comparing achieved lateral/longitudinal accelerations against earlier world-model predictions plus smoothness penalties.
- **Edge Compute Bridge (`chestnut`) & Gold Car Controls**:
  - `chestnut` uses custom reverse-engineered firmware on an `ASM2464PD` USB4-to-PCIe bridge (`8051` core, 512 kB SRAM DMA, `700 MB/s` over USB3 10 Gbit, 12V `LM51770` GPU rail) to attach desktop GPUs (e.g., AMD Radeon RX 9060) to `comma four`, copying full road-camera frames over USB and shipping pre-compiled ONNX models on HuggingFace.
  - Expands the **Gold Car** fleet (cars with controls accurate enough that every driving failure isolates a model failure) with the **Volkswagen ID.4** alongside Tesla Model 3/Y—achieving `350 ms` 50% lateral sine response (vs `423 ms` Model Y), tight feedforward longitudinal tracking without PID hacks, and acceleration-space curvature safety limits.

## Trade-offs & Gotchas
- **Tiny Label Bugs Dominate Production Failure Rates**: A camera distortion-matrix scaling bug in driver monitoring affected just `1.6%` of `comma four` frames (`0.32%` of total training data) yet accounted for **~75% of missed face detections** when drivers leaned back—showing how minuscule label corruption dominates tail safety metrics.
- **Residual RL vs. Unconstrained RL**: Freezing `pi_base` and bounding the RL residual via `tanh(pi_res(...))` preserves safe human-like nominal priors while letting 5-step TD3 absorb actuation noise and compounding drift.
- **Hardware-Software Coupling for Edge Scaling**: Unlocking 55x higher onboard FLOPs required custom bridge firmware, USB3 SerDes/SDM845 equalization tuning across 3 m cables, and a 10-rig burn-in test rack rather than software quantization alone.

## Graph Links
- Organization: [[comma-ai]]
- Builds on: [[comma-world-model-driving]]
- Techniques: [[world-model-pretraining]], [[closed-loop-rl-post-training]], [[agentic-self-improvement-harness]]
- Practices: [[agentic-closed-loop-flywheel]], [[closed-loop-eval-harness]], [[shadow-mode-data-engine]]
- Addresses: [[causal-confusion]], [[open-loop-closed-loop-gap]], [[inference-latency-bottleneck]], [[long-tail-data-scarcity]]
- Related: [[comma-ml-bugs-driving]], [[rad]]
