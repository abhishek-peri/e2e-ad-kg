---
id: technique/vectorized-scene-planning
type: technique
title: "Vectorized Query-Based Scene Representation & Planning"
stage: [mid-training]
paradigm: [modular-e2e]
tags: [vectorized-map, queries, transformer, planning-oriented]
summary: "Replaces dense rasterized occupancy/BEV grids with sparse vectorized agent and map queries passed end-to-end to the planner."
edges:
  builds_on: [technique/4d-occupancy-bev-pretraining]
  addresses_failure_mode: [failure_mode/inference-latency-bottleneck]
---

## Overview
Propagates compact learned queries for dynamic agents, vectorized lane polylines, and ego planning through cross-attention layers, cutting compute overhead dramatically compared to dense rasterized occupancy while remaining end-to-end differentiable.

## Graph Links
- Used in [[vad]], [[diffusiondrive]]
