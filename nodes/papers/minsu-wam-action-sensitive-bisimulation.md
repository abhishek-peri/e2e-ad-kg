---
id: paper/minsu-wam-action-sensitive-bisimulation
type: paper
title: "Why Reconstruction Hurts Driving: Minimal Sufficient World-Action Models via Action-Sensitive Bisimulation Flow Matching"
date: "2026-12-03"
arxiv_id: "2612.05187"
url: "https://arxiv.org/abs/2612.05187"
stage: [pre-training]
paradigm: [world-model]
read_status: skimmed
tags: [world-models, bisimulation, flow-matching, representation-learning]
summary: "MinSu-WAM replaces pixel reconstruction objectives with action-sensitive bisimulation flow matching to eliminate objective mismatch in world-action models."
edges:
  uses_technique: [technique/flow-matching-e2e-driving, technique/world-model-pretraining]
---

## Core Idea
Prevailing pixel-level or unconstrained latent reconstruction objectives in world-action models cause severe objective mismatch when applied to complex urban driving scenes. MinSu-WAM proposes action-sensitive bisimulation flow matching to ensure the latent representation retains only minimal sufficient task-relevant information for planning.

## Pre / Mid / Post-Training Breakdown
- Pre-training objective design for generative world models and world-action models.

## Engineering Takeaways & Limitations
1. Unconstrained video reconstruction wastes capacity on irrelevant background pixels.
2. Bisimulation metrics align world model pre-training directly with downstream action planning goals.

## Graph Links
- Connected nodes: [[world-model-pretraining]]
