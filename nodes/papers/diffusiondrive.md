---
id: paper/diffusiondrive
type: paper
title: "DiffusionDrive: Truncated Diffusion Model for End-to-End Autonomous Driving"
date: "2024-11-22"
venue: "CVPR 2025"
arxiv_id: "2411.15139"
url: "https://arxiv.org/abs/2411.15139"
code_url: "https://github.com/hustvl/DiffusionDrive"
stage: [mid-training, post-training]
paradigm: [diffusion-policy, modular-e2e]
read_status: deep-read
tags: [cvpr-2025, truncated-diffusion, real-time, multimodal-planning, navsim]
summary: "Replaces 20-step pure-noise diffusion with 2-step anchor-conditioned truncated diffusion, achieving 88.1 PDMS on NAVSIM at 45 FPS."
edges:
  builds_on: [paper/vad, paper/hydra-mdp]
  uses_technique: [technique/truncated-diffusion-planning, technique/vectorized-scene-planning]
  implements_practice: [practice/anchor-vocabulary-trajectory-head]
  addresses_failure_mode: [failure_mode/mode-collapse, failure_mode/inference-latency-bottleneck]
  compares_against: [paper/uniad, paper/vad, paper/hydra-mdp]
  evaluated_on:
    - target: benchmark/navsim
      metrics: { PDMS: 88.1, FPS: 45 }
  authored_by_org: [org/horizon-robotics]
---

## Core Idea
Addresses both mode collapse in regression planners and slow inference in standard diffusion planners by introducing a **truncated diffusion schedule**: during training and inference, noise is added only partially around K-means clustered multi-modal trajectory anchors (K=20), allowing a cascade diffusion decoder to generate diverse, high-precision trajectories in just **2 denoising steps**.

## Pre / Mid / Post-Training Breakdown
- **Pre-training**: ResNet-34 / multi-sensor BEV perception backbone (same setting as Transfuser/Hydra-MDP baselines).
- **Mid-training**: Cascade diffusion decoder trained with classification loss (selecting best anchor mode) + L1 reconstruction loss over truncated diffusion steps conditioned on BEV/agent/map queries.
- **Post-training / Inference**: 2-step DDIM truncated denoising runs at 45 FPS on an RTX 4090 (~10x faster than vanilla diffusion policies).

## Engineering Takeaways & Limitations
- Demonstrates that combining **discrete multi-modal priors (anchors)** with **continuous generative refinement (2-step diffusion)** gives the best latency/diversity trade-off.
- Still trained via imitation on open-loop/pseudo-closed-loop data; pairing diffusion planners with closed-loop RL post-training is an active next frontier.

## Graph Links
- Builds on [[vad]], [[hydra-mdp]]
- Technique: [[truncated-diffusion-planning]]
- Practice: [[anchor-vocabulary-trajectory-head]]
- Evaluated on [[navsim]]
