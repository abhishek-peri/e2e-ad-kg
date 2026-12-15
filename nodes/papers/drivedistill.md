---
id: paper/drivedistill
type: paper
title: "DriveDistill: A Unified Distillation Framework for Real-Time Autonomous Driving with Vision-Language-Action Models"
date: "2026-12-14"
arxiv_id: "2612.21380"
url: "https://arxiv.org/abs/2612.21380"
stage: [mid-training]
paradigm: [vla, modular-e2e]
read_status: skimmed
tags: [vla-distillation, real-time-inference, token-compression, model-efficiency]
summary: "DriveDistill proposes a unified distillation framework designed to compress heavy Vision-Language-Action (VLA) driving models into lightweight, real-time architectures while preserving complex reasoning and trajectory planning capabilities."
edges:
  addresses_failure_mode: [failure_mode/inference-latency-bottleneck]
  builds_on: [paper/emma]
  evaluated_on: [benchmark/nuscenes]
  uses_technique: [technique/adaptive-vla-efficiency, technique/dual-system-async-inference]
---

## Core Idea
While VLA models excel at open-world reasoning and interpretability, their heavyweight autoregressive decoding causes severe on-vehicle latency. DriveDistill transfers the multi-modal reasoning and action priors of teacher VLAs into efficient student architectures suitable for real-time vehicular deployment.

## Pre / Mid / Post-Training Breakdown
- Mid-Training: Knowledge distillation from large multi-modal teacher models to efficient student backbones using intermediate feature alignment and trajectory target matching.

## Engineering Takeaways & Limitations
1. Distilling VLA reasoning chains requires supervising both the explicit text tokens and the geometric waypoint distribution.
2. Essential step toward resolving the on-vehicle inference latency bottleneck for large vision-language driving models.

## Graph Links
- Connected nodes: [[adaptive-vla-efficiency]], [[dual-system-async-inference]], [[emma]], [[inference-latency-bottleneck]], [[nuscenes]]
