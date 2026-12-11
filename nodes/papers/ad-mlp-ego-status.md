---
id: paper/ad-mlp-ego-status
type: paper
title: "Is Ego Status All You Need for Open-Loop End-to-End Autonomous Driving?"
date: "2023-12-05"
venue: "CVPR 2024"
arxiv_id: "2312.03031"
url: "https://arxiv.org/abs/2312.03031"
stage: [cross-cutting]
paradigm: [imitation-learning]
read_status: deep-read
tags: [cvpr-2024, evaluation-critique, ego-status, shortcut-learning, benchmark-audit]
summary: "Demonstrated that a blind 3-layer MLP using only ego velocity/acceleration/command matches SOTA vision E2E planners on nuScenes open-loop L2, exposing a critical evaluation flaw."
edges:
  contradicts: [paper/uniad, paper/vad]
  addresses_failure_mode: [failure_mode/open-loop-closed-loop-gap]
  documents_practice: [practice/closed-loop-eval-harness]
  evaluated_on:
    - target: benchmark/nuscenes
      metrics: { notes: "Blind AD-MLP matches vision SOTA on open-loop L2" }
---

## Core Idea
Shows that open-loop nuScenes trajectories are dominated by smooth kinematic continuation (~75% straight driving). Feeding ego status directly into a tiny blind MLP (AD-MLP) achieves competitive L2 error without any camera or LiDAR input—proving open-loop L2 error fails to measure visual driving intelligence.

## Engineering Takeaways & Limitations
- Sparked the field-wide shift toward pseudo-closed-loop (`[[navsim]]`) and reactive closed-loop (`[[bench2drive]]`) benchmarks.
- Always run **ego-status ablation / dropout tests** during training and eval to ensure the network isn't ignoring perception.

## Graph Links
- Exposes [[open-loop-closed-loop-gap]]
- Motivates [[closed-loop-eval-harness]], [[navsim]], [[bench2drive]]
