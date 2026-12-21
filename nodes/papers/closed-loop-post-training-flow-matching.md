---
id: paper/closed-loop-post-training-flow-matching
type: paper
title: "Closed-Loop Post-Training of Flow-Matching Policies for Autonomous Driving"
date: "2026-12-17"
arxiv_id: "2612.29249"
url: "https://arxiv.org/abs/2612.29249"
stage: [post-training]
paradigm: [diffusion-policy, rl-e2e]
read_status: skimmed
tags: [flow-matching, closed-loop-rl, policy-post-training, distribution-shift]
summary: "Tackles compounding errors and distribution drift in flow-matching end-to-end driving policies by introducing closed-loop post-training protocols."
edges:
  addresses_failure_mode: [failure_mode/open-loop-closed-loop-gap, failure_mode/causal-confusion]
  builds_on: [paper/reinflow]
  evaluated_on: [benchmark/navsim, benchmark/bench2drive]
  uses_technique: [technique/flow-matching-e2e-driving, technique/closed-loop-rl-post-training]
---

## Core Idea
Behavior cloning leaves flow-matching and diffusion policies vulnerable to out-of-distribution states during autonomous execution. This paper investigates closed-loop post-training specifically adapted for flow-matching parameterizations, correcting compounding errors via simulation rollouts.

## Pre / Mid / Post-Training Breakdown
- Post-training: Adapts pre-trained open-loop flow-matching trajectories using active closed-loop supervision and policy rollouts.

## Engineering Takeaways & Limitations
['Flow-matching models are well-suited for closed-loop fine-tuning compared to traditional auto-regressive heads.', 'Mitigates covariate shift without collapsing multi-modal trajectory distributions.']

## Graph Links
- Connected nodes: [[bench2drive]], [[causal-confusion]], [[closed-loop-rl-post-training]], [[flow-matching-e2e-driving]], [[navsim]], [[open-loop-closed-loop-gap]], [[reinflow]]
