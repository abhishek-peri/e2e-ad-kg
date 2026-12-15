---
id: paper/joli-lidar-world-models
type: paper
title: "JoLI: Boosting Driving World Models with LiDAR Supervision"
date: "2026-12-10"
arxiv_id: "2612.17126"
url: "https://arxiv.org/abs/2612.17126"
stage: [pre-training]
paradigm: [world-model, occupancy-e2e]
read_status: skimmed
tags: [lidar-supervision, world-foundation-models, 3d-geometry, sensor-fusion]
summary: "JoLI enhances driving world models by integrating 360-degree LiDAR measurements as direct geometric supervision during pre-training, addressing the metric inaccuracies of image-only generation."
edges:
  addresses_failure_mode: [failure_mode/sim-to-real-visual-gap]
  builds_on: [paper/gaia-1]
  evaluated_on: [benchmark/wod-e2e]
  uses_technique: [technique/world-model-pretraining, technique/4d-occupancy-bev-pretraining]
---

## Core Idea
While video-based world foundation models generate visually plausible future frames, they often fail to capture precise metric depth and 3D structure. JoLI leverages dense LiDAR supervision to anchor world model representations in accurate physical geometry.

## Pre / Mid / Post-Training Breakdown
- Pre-training: Jointly forecasting RGB frames and metric LiDAR point clouds or occupancy volumes from multi-view sensor feeds.

## Engineering Takeaways & Limitations
1. LiDAR supervision provides crucial metric grounding that purely video-trained world models lack.
2. Improves downstream closed-loop simulation fidelity by preventing scale drift in long horizon rollouts.

## Graph Links
- Connected nodes: [[4d-occupancy-bev-pretraining]], [[gaia-1]], [[sim-to-real-visual-gap]], [[wod-e2e]], [[world-model-pretraining]]
