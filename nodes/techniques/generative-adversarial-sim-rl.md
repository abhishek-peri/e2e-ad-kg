---
id: technique/generative-adversarial-sim-rl
type: technique
title: "Adversarial & Steered World-Model Scenario Generation for Robust RL"
stage: [post-training]
paradigm: [rl-e2e, world-model]
tags: [adversarial-rl, min-max-game, steered-world-model, safety-critical, scenario-gen]
summary: "Couples closed-loop policy training with adversarial attackers, steered diffusion world-model imaginations, or evolutionary LLM agents to expose and fix long-tail failures."
edges:
  builds_on: [technique/closed-loop-rl-post-training, technique/world-model-pretraining]
  addresses_failure_mode: [failure_mode/long-tail-data-scarcity, failure_mode/causal-confusion]
---

## Overview
Moves beyond nominal simulation rollouts by actively steering video world models, co-evolving zero-sum adversarial traffic agents, or evolving safety-critical edge cases so closed-loop evaluation and RL post-training directly target policy blind spots.

## Graph Links
- Builds on [[closed-loop-rl-post-training]], [[world-model-pretraining]]
