---
id: paper/axe-alpasim-challenge
type: paper
title: "AXE: AlpaSim E2E Closed Loop Challenge Technical Report"
date: "2026-11-23"
venue: "NeurIPS 2026 Workshop (AlpaSim E2E Challenge Innovation Award)"
arxiv_id: "2611.30511"
url: "https://arxiv.org/abs/2611.30511"
stage: [post-training, full-stack]
paradigm: [rl-e2e, imitation-learning]
read_status: skimmed
tags: [neurips-2026, closed-loop-rl, data-curation, simulator-training, auto-labelling]
summary: "Presents a comprehensive end-to-end pipeline combining automated HD map labelling, imitation learning, and simulator-based reinforcement learning."
edges:
  addresses_failure_mode: [failure_mode/open-loop-closed-loop-gap]
  evaluated_on: [benchmark/bench2drive]
  implements_practice: [practice/closed-loop-eval-harness]
  uses_technique: [technique/closed-loop-rl-post-training]
---

## Core Idea
The paper outlines a full production-style pipeline for E2E autonomous driving that starts with data curation and auto-labelling, transitions through imitation learning on expert logs, and refines the policy using simulator-based reinforcement learning.

## Pre / Mid / Post-Training Breakdown
- Data Curation & Auto-Labelling: Automated HD map generation and demonstration filtering.
- Imitation Learning: Behavioral cloning initialization from large-scale logs.
- RL Post-Training: Simulator-driven policy optimization to close the open-loop/closed-loop gap.

## Engineering Takeaways & Limitations
Combining auto-labeled data curation with interactive simulator-based RL is critical for robust closed-loop performance.

## Graph Links
- Connected nodes: [[bench2drive]], [[closed-loop-eval-harness]], [[closed-loop-rl-post-training]], [[open-loop-closed-loop-gap]]
