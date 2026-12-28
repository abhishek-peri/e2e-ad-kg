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
tags: [flow-matching, closed-loop-rl, post-training, policy-refinement]
summary: "Tackles compounding errors in flow-matching driving policies via closed-loop post-training, mitigating out-of-distribution drift beyond behavior cloning."
edges:
  addresses_failure_mode: [failure_mode/open-loop-closed-loop-gap, failure_mode/causal-confusion]
  builds_on: [paper/reinflow]
  evaluated_on: [benchmark/navsim, benchmark/nuplan]
  uses_technique: [technique/flow-matching-e2e-driving, technique/closed-loop-rl-post-training]
---

## Core Idea
Imitation-learned flow-matching policies frequently drift when encountering states absent from static human logs. This work introduces an efficient closed-loop post-training framework that aligns flow-matching trajectory generators using interactive rollouts and reward guidance.

## Pre / Mid / Post-Training Breakdown
- Post-Training: Applies policy gradient / reinforcement learning techniques specifically tailored to continuous flow-matching action spaces.

## Engineering Takeaways & Limitations
1. Flow matching policies benefit substantially from iterative closed-loop correction. 2. Prevents the common pitfall of compounding error accumulation seen in pure behavior cloning.

## Graph Links
- Connected nodes: [[causal-confusion]], [[closed-loop-rl-post-training]], [[flow-matching-e2e-driving]], [[navsim]], [[nuplan]], [[open-loop-closed-loop-gap]], [[reinflow]]
