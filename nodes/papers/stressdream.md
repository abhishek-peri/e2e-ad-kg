---
id: paper/stressdream
type: paper
title: "StressDream: Steering Video World Models for Robust Policy Evaluation and Improvement"
date: "2026-05-29"
venue: "CoRL 2026"
arxiv_id: "2606.00267"
url: "https://arxiv.org/abs/2606.00267"
stage: [post-training]
paradigm: [world-model, diffusion-policy]
read_status: skimmed
tags: [corl-2026, video-world-model, noise-optimization, stress-testing, inference-steering]
summary: "Steers diffusion-based video world model imaginations toward high-impact yet plausible corner-case outcomes at inference time via initial-noise optimization for robust policy evaluation and improvement."
edges:
  uses_technique: [technique/world-model-pretraining, technique/generative-adversarial-sim-rl, technique/agentic-self-improvement-harness]
  addresses_failure_mode: [failure_mode/long-tail-data-scarcity]
---

## Core Idea
Video world models (WMs) have shown promise for policy evaluation and improvement by imagining realistic future observations conditioned on ego-robot actions. While WMs can model distributions over futures, policy evaluation and improvement typically rely on nominal imaginations, which can miss high-impact outcomes of robot actions unless prohibitively many samples are drawn. To enable robust policy evaluation and improvement over WM imaginations, we propose StressDream, which steers imaginations toward high-impact yet plausible outcomes specified at inference time by optimizing the initial noise of diffusion-based WMs. However, optimizing high-dimensional noise is challenging: the optimization must reason about nuanced, scene-dependent target events in generated videos while avoiding out-of-distribution (OOD) noise that yields implausible imaginations. We address this with two complementary objectives: a semantic objective with a Vision-Language Model that provides informative gradients by reasoning about the generated video, and a plausibility objective that prevents the optimized noise from drifting OOD. With state-of-the-art video world models for autonomous driving and robotic manipulation, we show that StressDream effectively steers imaginations toward high-impact yet plausible outcomes specified by text at inference time, such as task failures, enabling robust policy evaluation and improvement by identifying actions whose plausible futures include undesirable outcomes. Video results are available at https://stressdream.github.io/.

## Pre / Mid / Post-Training Breakdown
- **Post-training / Test-Time Steering**: Optimizes initial diffusion noise of a pretrained video world model to synthesize rare, high-impact rollouts without brute-force Monte Carlo sampling.
- **Policy Improvement**: Feeds steered worst-case imaginations directly back into policy evaluation and hardening.

## Engineering Takeaways & Limitations
- Nominal world-model rollouts waste samples on routine futures; steering latent noise makes world-model-in-the-loop safety testing sample-efficient.

## Graph Links
- Connected nodes: [[generative-adversarial-sim-rl]], [[long-tail-data-scarcity]], [[world-model-pretraining]]
