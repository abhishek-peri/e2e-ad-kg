---
id: paper/driversi
type: paper
title: "DriveRSI: Recursive Self-Improvement of World Action Models for End-to-end Autonomous Driving"
date: "2026-12-14"
arxiv_id: "2612.22613"
url: "https://arxiv.org/abs/2612.22613"
stage: [full-stack, post-training]
paradigm: [world-model, rl-e2e]
read_status: skimmed
tags: [world-action-model, recursive-self-improvement, closed-loop-rl, imagination]
summary: "DriveRSI introduces a recursive self-improvement framework for World Action Models (WAMs), enabling them to leverage their imagined future scene dynamics and ego trajectories for policy self-improvement rather than mere action generation."
edges:
  addresses_failure_mode: [failure_mode/open-loop-closed-loop-gap, failure_mode/long-tail-data-scarcity]
  builds_on: [paper/ad-r1]
  evaluated_on: [benchmark/bench2drive]
  implements_practice: [practice/agentic-closed-loop-flywheel]
  uses_technique: [technique/closed-loop-rl-post-training, technique/latent-world-action-reasoning]
---

## Core Idea
Most existing world action models utilize forecasting strictly as an auxiliary head or for open-loop rollout generation. DriveRSI closes the loop by using the model's own imagined consequences for policy optimization and self-correction, mitigating long-tail data scarcity through recursive self-play.

## Pre / Mid / Post-Training Breakdown
- Pre-training/Mid-training: Learning joint world-action representations over multi-view video and ego tokens.
- Post-Training: Utilizing recursive self-improvement loops where the world action model generates and filters synthetic rollouts for policy fine-tuning.

## Engineering Takeaways & Limitations
1. Using world models as generators for policy self-improvement reduces reliance on large human demonstration sets.
2. Ensuring the stability of recursive self-improvement requires robust value or reward filtering to prevent compounding world model hallucinations.

## Graph Links
- Connected nodes: [[ad-r1]], [[agentic-closed-loop-flywheel]], [[bench2drive]], [[closed-loop-rl-post-training]], [[latent-world-action-reasoning]], [[long-tail-data-scarcity]], [[open-loop-closed-loop-gap]]
