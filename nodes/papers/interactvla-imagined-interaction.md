---
id: paper/interactvla-imagined-interaction
type: paper
title: "InteractVLA: Self-Improving Autonomous Driving through Imagined Interaction"
date: "2026-12-09"
arxiv_id: "2612.14504"
url: "https://arxiv.org/abs/2612.14504"
stage: [post-training, mid-training]
paradigm: [vla, world-model]
read_status: skimmed
tags: [vla-driving, imagined-interaction, self-improving-agents, closed-loop-adaptation]
summary: "Introduces InteractVLA to overcome offline data limits in Vision-Language-Action driving models via self-improving imagined interactions."
edges:
  addresses_failure_mode: [failure_mode/reasoning-planning-disconnect, failure_mode/long-tail-data-scarcity]
  builds_on: [paper/emma, paper/minddrive]
  evaluated_on: [benchmark/bench2drive]
  uses_technique: [technique/vla-cot-adaptation, technique/closed-loop-rl-post-training]
---

## Core Idea
VLA models are traditionally constrained by static offline datasets which fail to provide feedback on counterfactual or self-induced policy states. InteractVLA incorporates imagined agent interactions to generate dynamic training signals, enabling self-improvement without explicit human corrections.

## Pre / Mid / Post-Training Breakdown
- Mid/Post-training: Augments standard VLA instruction tuning with imagined interactive rollouts and reward modeling.

## Engineering Takeaways & Limitations
['Addresses the limitation of static multi-modal driving datasets.', 'Enhances reasoning consistency in interactive multi-agent traffic scenarios.']

## Graph Links
- Connected nodes: [[bench2drive]], [[closed-loop-rl-post-training]], [[emma]], [[long-tail-data-scarcity]], [[minddrive]], [[reasoning-planning-disconnect]], [[vla-cot-adaptation]]
