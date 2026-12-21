---
id: paper/driversi-world-action-models
type: paper
title: "DriveRSI: Recursive Self-Improvement of World Action Models for End-to-end Autonomous Driving"
date: "2026-12-14"
arxiv_id: "2612.22613"
url: "https://arxiv.org/abs/2612.22613"
stage: [post-training, mid-training]
paradigm: [world-model, rl-e2e]
read_status: skimmed
tags: [world-action-models, recursive-self-improvement, imagined-trajectories, closed-loop-rl]
summary: "Proposes DriveRSI, enabling World Action Models (WAMs) to recursively self-improve by leveraging their own imagined future scene dynamics for policy post-training."
edges:
  addresses_failure_mode: [failure_mode/long-tail-data-scarcity, failure_mode/open-loop-closed-loop-gap]
  builds_on: [paper/ad-r1]
  evaluated_on: [benchmark/bench2drive]
  uses_technique: [technique/closed-loop-rl-post-training, technique/latent-world-action-reasoning]
---

## Core Idea
World action models typically restrict their imagination to generating action tokens or passive future videos. DriveRSI closes the loop by using model-generated rollouts and anticipated scene dynamics to actively train and self-improve the driving policy in a recursive feedback loop.

## Pre / Mid / Post-Training Breakdown
- Mid/Post-training: Jointly updates world action representations and policy weights using model-generated simulation rollouts.

## Engineering Takeaways & Limitations
['Recursive self-improvement reduces dependency on massive offline human demonstration datasets.', 'Leveraging imagination for policy gradient updates bridges simulation and real-world robustness.']

## Graph Links
- Connected nodes: [[ad-r1]], [[bench2drive]], [[closed-loop-rl-post-training]], [[latent-world-action-reasoning]], [[long-tail-data-scarcity]], [[open-loop-closed-loop-gap]]
