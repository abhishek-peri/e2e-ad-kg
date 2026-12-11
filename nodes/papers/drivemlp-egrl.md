---
id: paper/drivemlp-egrl
type: paper
title: "DriveMLP: When Training Strategy Outperforms Model Complexity in Autonomous Driving"
date: "2026-10-21"
venue: "CoRL 2026"
arxiv_id: "2610.29676"
url: "https://arxiv.org/abs/2610.29676"
stage: [post-training]
paradigm: [rl-e2e, imitation-learning]
read_status: skimmed
tags: [corl-2026, egrl, closed-loop-rl, training-strategy, simplicity]
summary: "Demonstrates that Expert-Guided RL (EGRL)—using RL purely as a closed-loop optimizer with logged-expert trajectory-distance rewards—enables a simple DriveMLP to beat far heavier architectures."
edges:
  builds_on: [paper/ad-mlp-ego-status, paper/rad]
  uses_technique: [technique/closed-loop-rl-post-training]
  addresses_failure_mode: [failure_mode/causal-confusion, failure_mode/open-loop-closed-loop-gap]
---

## Core Idea
Learning motion planning policies that remain reliable under closed-loop execution is a central challenge in Autonomous Driving (AD). Imitation Learning (IL) scales well to large AD datasets but suffers from distribution shift, causal confusion, and compounding errors under closed-loop execution. In contrast, Reinforcement Learning (RL) typically requires handcrafted rule-based rewards and massive simulation. We study a simple closed-loop IL framework that uses RL purely as an optimization tool, guided by a trajectory-distance reward derived from logged expert data. We refer to this training strategy as Expert-Guided RL (EGRL). Through a controlled empirical study we find evidence that the training procedure, rather than model size and complexity, accounts for a substantial part of the performance gains. We then introduce DriveMLP, a lightweight MLP policy trained with EGRL, as a simple instantiation of these findings. It achieves a score of 86.51 on the nuPlan Val14 Reactive benchmark, a +3.2 point improvement over the previous best IL planner (Flow Planner), with >15x faster inference. Code is available at: https://github.com/alessandro-canevaro/DriveMLP .

## Pre / Mid / Post-Training Breakdown
- **Post-training (EGRL)**: Replaces brittle handcrafted rule-based RL rewards with a trajectory-distance reward derived directly from logged expert data executed in closed-loop rollouts.
- **Controlled Scaling Insight**: Shows closed-loop optimization strategy outweighs raw architectural complexity.

## Engineering Takeaways & Limitations
- Bridges imitation learning and RL by eliminating complex reward engineering while still curing open-loop covariate shift.
- Reinforces an important engineering lesson: invest in closed-loop training objectives before scaling model complexity.

## Graph Links
- Connected nodes: [[ad-mlp-ego-status]], [[causal-confusion]], [[closed-loop-rl-post-training]], [[open-loop-closed-loop-gap]], [[rad]]
