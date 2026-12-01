---
id: technique/world-model-pretraining
type: technique
title: "Generative World Model Pre-Training (Video / 4D Token Forecasting)"
stage: [pre-training]
paradigm: [world-model]
tags: [video-generation, 4d-forecasting, autoregressive, diffusion, simulation]
summary: "Self-supervised pre-training predicting future multi-view video, latent tokens, or 4D occupancy conditioned on ego actions and text."
edges:
  addresses_failure_mode: [failure_mode/long-tail-data-scarcity]
---

## Overview
Learns physics, agent interactions, and road semantics directly from massive unlabeled driving video by predicting future frames or latent world tokens conditioned on ego actions. Serves dual roles:
1. **Representation pre-training** for downstream E2E driving policies.
2. **Controllable neural simulator** for synthetic long-tail data generation and closed-loop RL rollouts.

## Graph Links
- Used in [[gaia-1]], [[rad]], [[wayve-gaia-world-models]], [[nvidia-cosmos-physical-ai]]
