---
id: paper/uniad
type: paper
title: "Planning-oriented Autonomous Driving (UniAD)"
date: "2022-12-20"
venue: "CVPR 2023 (Best Paper)"
arxiv_id: "2212.10156"
url: "https://arxiv.org/abs/2212.10156"
code_url: "https://github.com/OpenDriveLab/UniAD"
stage: [full-stack, mid-training]
paradigm: [modular-e2e]
read_status: reference
tags: [cvpr-2023, planning-oriented, query-interface, bevformer, seminal]
summary: "Unified full-stack E2E architecture linking tracking, mapping, motion forecasting, occupancy, and planning via differentiable query interfaces."
edges:
  uses_technique: [technique/4d-occupancy-bev-pretraining]
  evaluated_on:
    - target: benchmark/nuscenes
      metrics: { L2_avg_m: 1.03, collision_pct: 0.31 }
  authored_by_org: [org/opendrivelab]
---

## Core Idea
Rather than optimizing perception/prediction tasks in isolation or collapsing everything into a black-box CNN, UniAD connects full-stack driving modules (TrackFormer -> MapFormer -> MotionFormer -> OccFormer -> Planner) through differentiable Transformer queries, prioritizing every upstream representation for downstream planning.

## Pre / Mid / Post-Training Breakdown
- **Pre-training**: BEVFormer multi-camera BEV encoder pre-trained on 3D detection/tracking.
- **Mid-training**: Staged joint multi-task training across perception, motion forecasting, occupancy prediction, and planning heads.
- **Post-training**: Collision-avoidance trajectory optimization using predicted future occupancy maps.

## Engineering Takeaways & Limitations
- Proved query-based modular E2E design scales cleanly and improves safety over disconnected pipelines.
- Heavy dense occupancy/BEV compute limits real-time FPS (later addressed by vectorized designs like `[[vad]]`).
- Open-loop nuScenes evaluation later received scrutiny regarding ego-status shortcuts (`[[ad-mlp-ego-status]]`).

## Graph Links
- Built upon by [[vad]], [[hydra-mdp]]
- Evaluated on [[nuscenes]]
- Organization: [[opendrivelab]]
