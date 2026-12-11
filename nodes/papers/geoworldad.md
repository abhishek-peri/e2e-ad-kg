---
id: paper/geoworldad
type: paper
title: "GeoWorldAD: Geometry World Action Model for Autonomous Driving"
date: "2026-07-20"
venue: "CoRL 2026"
arxiv_id: "2607.17521"
url: "https://arxiv.org/abs/2607.17521"
stage: [pre-training, mid-training]
paradigm: [world-model, occupancy-e2e]
read_status: skimmed
tags: [corl-2026, world-action-model, 3d-geometry, latent-future-tokens]
summary: "A Geometry World Action Model that grounds E2E trajectory planning in ego-aligned 3D space and anticipates short-horizon scene evolution via latent future geometry tokens."
edges:
  uses_technique: [technique/latent-world-action-reasoning, technique/4d-occupancy-bev-pretraining]
  addresses_failure_mode: [failure_mode/causal-confusion, failure_mode/inference-latency-bottleneck]
---

## Core Idea
Autonomous driving requires both safe and efficient planning decisions in dynamic 3D environments. Although recent Vision/Video-Action models learn policies directly from visual observations and scale well with advances in vision transformers and large-scale training data, they often lack explicit geometric grounding and future-aware spatial guidance, limiting their ability to balance collision avoidance and driving progress. In this work, we propose GeoWorldAD, a geometry world action model that grounds trajectory planning in ego-aligned 3D space and anticipates short-horizon scene evolution with latent future geometry tokens. Present geometry provides essential spatial constraints for safe planning, while future geometry reveals how surrounding agents and ego-centric free space may evolve, reducing overly conservative decisions without sacrificing safety. To efficiently exploit these geometric cues, GeoWorldAD progressively aggregates multi-scale present geometry and latent future geometry through iterative trajectory refinement. Experiments on NAVSIM v1 and v2 demonstrate state-of-the-art performance, highlighting the effectiveness of explicit 3D geometry grounding and future geometry world modeling for safe and efficient autonomous driving.

## Pre / Mid / Post-Training Breakdown
- **Pre/Mid-training**: Grounds visual observations in ego-aligned 3D space while predicting compact latent future geometry tokens rather than full RGB video frames.
- **Planning**: Uses predicted 3D geometric evolution to balance collision avoidance and ego progress.

## Engineering Takeaways & Limitations
- Shows that predicting future 3D latent geometry gives world-action models spatial precision without pixel-video generation overhead.

## Graph Links
- Connected nodes: [[4d-occupancy-bev-pretraining]], [[causal-confusion]], [[inference-latency-bottleneck]], [[latent-world-action-reasoning]]
