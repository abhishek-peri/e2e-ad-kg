---
id: paper/vad
type: paper
title: "VAD: Vectorized Scene Representation for Efficient Autonomous Driving"
date: "2023-03-21"
venue: "ICCV 2023"
arxiv_id: "2303.12077"
url: "https://arxiv.org/abs/2303.12077"
code_url: "https://github.com/hustvl/VAD"
stage: [mid-training]
paradigm: [modular-e2e]
read_status: reference
tags: [iccv-2023, vectorized, real-time, planning-constraints]
summary: "Replaces dense rasterized occupancy with vectorized agent/map queries and instance-level planning constraints, running ~2.5x faster than UniAD."
edges:
  builds_on: [paper/uniad]
  uses_technique: [technique/vectorized-scene-planning, technique/4d-occupancy-bev-pretraining]
  addresses_failure_mode: [failure_mode/inference-latency-bottleneck]
  evaluated_on:
    - target: benchmark/nuscenes
      metrics: { L2_avg_m: 0.72, collision_pct: 0.22 }
    - target: benchmark/bench2drive
      metrics: { notes: "Common baseline on closed-loop Bench2Drive" }
  authored_by_org: [org/horizon-robotics]
---

## Core Idea
Models the entire driving scene as compact vectorized instances (agent motion vectors + map polylines) rather than dense occupancy grids, pairing vectorized queries with explicit vectorized planning constraints (ego-agent collision, ego-boundary, ego-lane directional losses).

## Pre / Mid / Post-Training Breakdown
- **Pre-training**: Multi-view BEV encoder backbone.
- **Mid-training**: End-to-end joint learning of vectorized map, agent motion, and ego planning with vectorized geometric safety losses.

## Engineering Takeaways & Limitations
- Significantly faster inference than dense-grid E2E models (`[[uniad]]`), establishing the vectorized foundation for VADv2, `[[diffusiondrive]]`, and `[[rad]]`.
- Unimodal planning head still vulnerable to multi-modal averaging (`[[mode-collapse]]`).

## Graph Links
- Builds on [[uniad]]
- Extended by [[diffusiondrive]], [[rad]]
- Organization: [[horizon-robotics]]
