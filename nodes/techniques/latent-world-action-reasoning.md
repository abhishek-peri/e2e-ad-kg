---
id: technique/latent-world-action-reasoning
type: technique
title: "Latent World-Action & Multi-Agent Rollout Reasoning"
stage: [pre-training, mid-training, post-training]
paradigm: [world-model, vla]
tags: [world-action-model, latent-world-model, multi-agent-rollout, 3d-geometry]
summary: "Unifies world modeling and action planning inside compact latent, geometric, or agent-centric token spaces rather than expensive pixel-level video generation."
edges:
  builds_on: [technique/world-model-pretraining, technique/vla-cot-adaptation]
  addresses_failure_mode: [failure_mode/reasoning-planning-disconnect, failure_mode/inference-latency-bottleneck]
---

## Overview
Replaces expensive pixel-autoregressive video rollouts and unconstrained textual CoT with physics-grounded, agent-centric, or 3D geometric latent world tokens that directly condition trajectory generation and enable scalable closed-loop latent rollouts.

## Graph Links
- Builds on [[world-model-pretraining]], [[vla-cot-adaptation]]
