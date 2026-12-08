---
id: paper/trailblazer-speculative-trajectory-decoding
type: paper
title: "Trailblazer: Speculative Trajectory Decoding for Faster Autoregressive Driving VLAs"
date: "2026-12-01"
arxiv_id: "2612.01806"
url: "https://arxiv.org/abs/2612.01806"
stage: [post-training]
paradigm: [vla]
read_status: skimmed
tags: [vla, speculative-decoding, latency-reduction, trajectory-planning]
summary: "Trailblazer introduces speculative trajectory decoding to accelerate autoregressive driving VLAs by exploiting the smoothness of near-term waypoints."
edges:
  addresses_failure_mode: [failure_mode/inference-latency-bottleneck]
  uses_technique: [technique/vla-cot-adaptation]
---

## Core Idea
Autoregressive vision-language-action (VLA) models offer strong expressivity for trajectory planning but suffer from high inference latency due to sequential token generation. Trailblazer leverages the insight that near-term driving waypoints are predictable and admit high-probability draft sequences, enabling speculative decoding to dramatically speed up inference cycles without sacrificing planning accuracy.

## Pre / Mid / Post-Training Breakdown
- Post-training inference acceleration technique specifically designed for autoregressive VLA driving policies.

## Engineering Takeaways & Limitations
1. Speculative decoding bridges the gap between expressive autoregressive VLA models and real-time on-vehicle latency constraints.
2. Exploiting temporal correlation in near-term vehicle control tokens is key to effective draft generation.

## Graph Links
- Connected nodes: [[inference-latency-bottleneck]], [[vla-cot-adaptation]]
