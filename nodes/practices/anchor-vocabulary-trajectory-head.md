---
id: practice/anchor-vocabulary-trajectory-head
type: practice
title: "Clustered Trajectory Vocabulary / Multi-Mode Anchor Planning Heads"
stage: [mid-training]
eng_area: [architecture]
tags: [planning-head, k-means-anchors, multimodal, trajectory-scoring]
summary: "Replace unimodal waypoint regression with K-means clustered trajectory vocabularies scored by multi-objective heads or refined via 2-step truncated diffusion."
edges:
  addresses_failure_mode: [failure_mode/mode-collapse]
  uses_technique: [technique/truncated-diffusion-planning, technique/multi-teacher-hydration-distillation]
---

## Problem & Production Context
Direct regression of `(x_t, y_t)` waypoints collapses multi-modal driving decisions into unsafe averages and makes it hard to inject rule-based safety priors cleanly.

## Engineering Pattern
1. Cluster expert trajectories (e.g., K = 20–8,192 anchors depending on scoring vs. diffusion refinement) spanning kinematic turns, lane changes, and speed profiles.
2. Either score the vocabulary via multi-teacher heads (`[[hydra-mdp]]`) or use anchors as starting priors for 2-step truncated diffusion refinement (`[[diffusiondrive]]`).
3. Provides natural interpretability, deterministic fallback bounds, and real-time latency on edge hardware.

## Graph Links
- Implemented in [[hydra-mdp]], [[diffusiondrive]]
