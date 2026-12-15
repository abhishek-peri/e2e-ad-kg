---
id: paper/interactvla
type: paper
title: "InteractVLA: Self-Improving Autonomous Driving through Imagined Interaction"
date: "2026-12-09"
arxiv_id: "2612.14504"
url: "https://arxiv.org/abs/2612.14504"
stage: [mid-training, post-training]
paradigm: [vla, world-model, rl-e2e]
read_status: skimmed
tags: [imagined-interaction, self-improving-vla, closed-loop-learning, world-action-reasoning]
summary: "InteractVLA advances vision-language-action models beyond static offline demonstrations by enabling self-improvement through imagined agent-environment interactions."
edges:
  addresses_failure_mode: [failure_mode/causal-confusion, failure_mode/open-loop-closed-loop-gap]
  builds_on: [paper/minddrive]
  evaluated_on: [benchmark/bench2drive]
  uses_technique: [technique/closed-loop-rl-post-training, technique/vla-cot-adaptation]
---

## Core Idea
Offline VLA fine-tuning suffers from covariate shift because models never experience the consequences of suboptimal actions. InteractVLA incorporates imagined interactive rollouts into the VLA training loop, allowing the model to evaluate counterfactual futures and self-correct.

## Pre / Mid / Post-Training Breakdown
- Mid-Training / Post-Training: Generating counterfactual trajectories and simulating interactive traffic agent responses to supervise VLA decision-making.

## Engineering Takeaways & Limitations
1. Connecting VLA token prediction with world-model imagination bridges the open-loop to closed-loop performance gap.
2. Overcomes the limitations of static demonstration datasets in handling rare interactive edge cases.

## Graph Links
- Connected nodes: [[bench2drive]], [[causal-confusion]], [[closed-loop-rl-post-training]], [[minddrive]], [[open-loop-closed-loop-gap]], [[vla-cot-adaptation]]
