---
id: paper/steer-adaptive-reasoning
type: paper
title: "STEER: Route-Aware Adaptive Reasoning for Autonomous Driving"
date: "2026-10-31"
venue: "NeurIPS 2026"
arxiv_id: "2611.00718"
url: "https://arxiv.org/abs/2611.00718"
stage: [post-training, mid-training]
paradigm: [vla]
read_status: skimmed
tags: [neurips-2026, adaptive-reasoning, overthinking, route-aware, efficient-vla]
summary: "Prevents VLA 'overthinking' by using route-aware adaptive reasoning that triggers deliberate Chain-of-Thought only on complex maneuvers while executing routine driving directly."
edges:
  uses_technique: [technique/adaptive-vla-efficiency, technique/vla-cot-adaptation]
  addresses_failure_mode: [failure_mode/reasoning-planning-disconnect, failure_mode/inference-latency-bottleneck]
---

## Core Idea
Vision-language action (VLA) models excel for end-to-end autonomous driving, yet their tendency to over-invoke chain-of-thought (CoT) reasoning mirrors a human cognitive pitfall: overthinking. Just as deliberate reasoning can slow or mislead human judgment in routine tasks, excessive CoT in VLA incurs unnecessary compute overhead and can paradoxically degrade planning performance. Recent research tackles this via adaptive reasoning, which dynamically modulates inference complexity by selectively triggering CoT for complex scenes while responding directly to routine ones. While prior adaptive methods rely on implicit adaptation, recent work shows that explicitly optimizing the route between CoT and direct responses yields superior performance, assuming scene-difficulty annotations which are labor-intensive, poorly scalable, and prone to error due to the subjectivity of judging driving complexity. We explore, for the first time, whether adaptive reasoning with explicit route optimization can be achieved without any scene-difficulty labeling. We introduce STEER, a generic over-reasoning mitigation strategy featuring two key components: (i) routing uncertainty-aware rollout, which calibrates sampling to align routing diversity with model uncertainty; and (ii) cross-route advantage credit assignment, which introduces a differential metric to reinforce optimal routing decisions based on environmental rewards rather than subjective labels. Extensive experiments on NAVSIM v1/v2 demonstrate that STEER is competitive with state-of-the-art methods in both planning quality and the Pareto front of inference efficiency.

## Pre / Mid / Post-Training Breakdown
- **Mid/Post-training**: Modulates test-time compute explicitly conditioned on route/scene complexity rather than blindly invoking CoT every frame.

## Engineering Takeaways & Limitations
- Excessive CoT does not merely waste compute—it can actively degrade routine trajectory stability through overthinking.

## Graph Links
- Connected nodes: [[adaptive-vla-efficiency]], [[inference-latency-bottleneck]], [[reasoning-planning-disconnect]], [[vla-cot-adaptation]]
