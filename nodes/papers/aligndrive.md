---
id: paper/aligndrive
type: paper
title: "AlignDrive: Aligned Lateral-Longitudinal Planning for End-to-End Autonomous Driving"
date: "2026-01-05"
venue: "NeurIPS 2026"
arxiv_id: "2601.01762"
url: "https://arxiv.org/abs/2601.01762"
stage: [mid-training]
paradigm: [modular-e2e]
read_status: skimmed
tags: [neurips-2026, lateral-longitudinal, cascaded-planning, anchor-regression]
summary: "Replaces parallel planning heads with a cascaded path-conditioned architecture that explicitly couples longitudinal speed decisions with agent interactions along the planned lateral path."
edges:
  builds_on: [paper/vad, paper/hydra-mdp]
  uses_technique: [technique/vectorized-scene-planning]
  implements_practice: [practice/anchor-vocabulary-trajectory-head]
  addresses_failure_mode: [failure_mode/mode-collapse]
---

## Core Idea
Practical autonomous driving requires models that generalize by reasoning through spatial-temporal possibilities to exclude unsafe outcomes. While state-of-the-art (SOTA) methods use parallel planning architectures, they fail to explicitly couple speed decisions with agent behavior along the driving path, leading to suboptimal coordination. To address this, we propose a cascaded framework that transforms longitudinal planning from an independent prediction task into a path-conditioned reasoning process. On the model side, we introduce an anchor-based regression design that conditions longitudinal prediction on the lateral drive path, and reformulate longitudinal planning as 1D displacement prediction along the path. This reduces geometric uncertainty and sharpens the model's focus on interaction-driven dynamics. On the data side, we introduce a planning-oriented data augmentation strategy that simulates rare safety-critical events by programmatically inserting agents and relabeling longitudinal targets to enforce collision avoidance. Evaluated on the challenging Bench2Drive benchmark, our method achieves SOTA performance with a driving score of 89.07 and a success rate of 73.18%, demonstrating significantly improved coordination and safety. Further evaluation on Fail2Drive confirms strong generalization to rare edge cases where parallel formulations typically fail. Project page:https://yanhaowu.github.io/AlignDrive/.

## Pre / Mid / Post-Training Breakdown
- **Mid-training Architecture**: Anchor-based cascaded regression conditioning longitudinal speed planning directly on the predicted lateral driving corridor and surrounding agents.

## Engineering Takeaways & Limitations
- Highlights a practical planning inductive bias: factoring lateral path selection before longitudinal speed reasoning improves multi-agent yield/merge coordination.

## Graph Links
- Connected nodes: [[anchor-vocabulary-trajectory-head]], [[hydra-mdp]], [[mode-collapse]], [[vad]], [[vectorized-scene-planning]]
