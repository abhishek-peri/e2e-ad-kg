---
id: paper/drivemind-belief-tracking
type: paper
title: "DriveMind: Mind-Evolving Belief Tracking for Closed-Loop Autonomous Driving"
date: "2026-10-23"
venue: "NeurIPS 2026"
arxiv_id: "2610.32069"
url: "https://arxiv.org/abs/2610.32069"
stage: [mid-training, post-training]
paradigm: [vla]
read_status: skimmed
tags: [neurips-2026, belief-tracking, particle-filter, closed-loop, mllm]
summary: "Equipping MLLM drivers with particle-filter-inspired multi-hypothesis belief tracking so the planner maintains and reweights competing scene interpretations across frames instead of locking onto single-frame errors."
edges:
  uses_technique: [technique/vla-cot-adaptation]
  addresses_failure_mode: [failure_mode/causal-confusion, failure_mode/mode-collapse]
---

## Core Idea
Recent multimodal large language models (MLLMs) can perceive a traffic scene, reason about it, and propose a driving action within a single model. However, existing MLLM-based drivers reason from scratch at each frame and commit to a single explanation, discarding earlier hypotheses about the scene. When the scene is ambiguous, the agent locks in on the wrong interpretation and acts on it before evidence accumulates. In this paper, we propose DriveMind, an MLLM-based driving framework that keeps several hypotheses about the scene alive at the same time and updates their weights as new frames arrive. Inspired by particle filtering, DriveMind propagates each hypothesis through a VLM, scores it against the current observation, and resamples to maintain diversity. On Bench2Drive, adding belief tracking to the same driving pipeline improves the Driving Score (DS) from 68.50 to 81.37 and the Success Rate (SR) from 41.36% to 54.09%. The largest gains occur on ambiguous scenarios such as unsignalized intersections (+20.0 DS) and oncoming-traffic interactions (+20.5 DS). Beyond the overall metrics, DriveMind also improves fine-grained interactive driving abilities such as merging, emergency braking, and give-way.

## Pre / Mid / Post-Training Breakdown
- **Closed-Loop Temporal Inference**: Maintains parallel linguistic/scene hypotheses across sequential frames and updates hypothesis weights as new visual evidence arrives.

## Engineering Takeaways & Limitations
- Fixes a major flaw in frame-by-frame MLLM drivers: premature commitment to a single ambiguous scene interpretation.

## Graph Links
- Connected nodes: [[causal-confusion]], [[mode-collapse]], [[vla-cot-adaptation]]
