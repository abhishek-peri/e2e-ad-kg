---
id: paper/maple-latent-play
type: paper
title: "MAPLE: Latent Multi-Agent Play for End-to-End Autonomous Driving"
date: "2026-05-13"
venue: "NeurIPS 2026"
arxiv_id: "2605.14201"
url: "https://arxiv.org/abs/2605.14201"
stage: [post-training, mid-training]
paradigm: [vla, world-model, rl-e2e]
read_status: skimmed
tags: [neurips-2026, latent-play, multi-agent, closed-loop, vla]
summary: "Enables scalable reactive closed-loop training via multi-agent rollouts inside a VLA's latent space, where ego and nearby traffic agents independently react over multi-step horizons."
edges:
  builds_on: [paper/gero-scenario-rollouts]
  uses_technique: [technique/latent-world-action-reasoning, technique/closed-loop-rl-post-training]
  addresses_failure_mode: [failure_mode/causal-confusion, failure_mode/open-loop-closed-loop-gap]
  authored_by_org: [org/qualcomm-ai]
---

## Core Idea
Vision-language-action (VLA) models are effective as end-to-end motion planners, but can be brittle when evaluated in closed-loop settings due to being trained under traditional imitation learning framework. Existing closed-loop supervision approaches lack scalability and fail to completely model a reactive environment. We propose MAPLE, a novel framework for reactive, multi-agent rollout of a dynamic driving scenario in the latent space of the VLA model. The ego vehicle and nearby traffic agents are independently controlled over multi-step horizons, while being reactive to other agents in the scene, enabling closed-loop training. MAPLE consists of two training stages: (1) supervised fine-tuning on the latent rollouts based on ground-truth trajectories, followed by (2) reinforcement learning with global and agent -specific rewards that encourage safety, progress, and interaction realism. We further propose diversity rewards that encourage the model to generate planning behaviors that may not be present in logged driving data. Notably, our closed-loop training framework is scalable and does not require external simulators, which can be computationally expensive to run and have limited visual fidelity to the real-world. MAPLE achieves state-of-the-art driving performance on Bench2Drive and demonstrates scalable, closed-loop multi-agent play for robust E2E autonomous driving systems.

## Pre / Mid / Post-Training Breakdown
- **Post-training (Latent Multi-Agent Rollouts)**: Simulates reactive multi-agent interactions directly inside VLA latent space instead of relying on expensive pixel rendering or non-reactive log replay.

## Engineering Takeaways & Limitations
- Solves two bottlenecks of closed-loop VLA training simultaneously: simulator scalability and reactive multi-agent modeling.

## Graph Links
- Connected nodes: [[causal-confusion]], [[closed-loop-rl-post-training]], [[gero-scenario-rollouts]], [[latent-world-action-reasoning]], [[open-loop-closed-loop-gap]], [[qualcomm-ai]]
