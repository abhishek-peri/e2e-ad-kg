---
id: paper/closed-loop-dynamic-data-mixture
type: paper
title: "Closed Loop Dynamic Driving Data Mixture for Real-Synthetic Co-Training"
date: "2026-05-20"
venue: "NeurIPS 2026 (Spotlight)"
arxiv_id: "2605.21372"
url: "https://arxiv.org/abs/2605.21372"
stage: [pre-training, mid-training]
paradigm: [imitation-learning, world-model]
read_status: skimmed
tags: [neurips-2026, spotlight, data-mixture, real-synthetic, co-training, data-scaling]
summary: "NeurIPS 2026 Spotlight proposing closed-loop dynamic data mixture optimization to choose optimal scene types and quantities for real-synthetic E2E driving co-training under fixed compute budgets."
edges:
  uses_technique: [technique/real-synthetic-data-mixing, technique/agentic-self-improvement-harness]
  implements_practice: [practice/shadow-mode-data-engine, practice/agentic-closed-loop-flywheel]
  addresses_failure_mode: [failure_mode/long-tail-data-scarcity, failure_mode/sim-to-real-visual-gap]
---

## Core Idea
Data scaling is fundamental to modern deep learning, and grows increasingly critical as autonomous driving shifts to end-to-end learning. Real-world driving data is expensive to annotate and scene-biased, making real-synthetic co-training with near-infinite synthetic data a promising direction. However, naively incorporating all available synthetic data is inefficient and leads to distribution shifts, and optimizing data mixture under practical training budgets remains a critical yet under-explored problem. In this sense, we claim that the mixture of training data requires clear guidance in terms of scene types and quantities. Particularly in this work, we conceptualize the data mixture approximately as a dynamic optimization process that iteratively adjusts the training data mixture to maximize model performance, guided by closed-loop evaluation feedback, and propose AutoScale, a fully automated closed-loop data engine unifying scene representation, data mixture optimization and retrieval, as well as model training and evaluation. Specifically, we propose Graph Regularized AutoEncoder (Graph-RAE) for driving scene representations, introduce Cluster-aware Gradient Ascent (Cluster-GA) for cluster-wise importance estimation and reweighting, and perform cluster-guided vector retrieval to select high-value samples. Experiments on NavSim demonstrate that AutoScale outperforms vanilla co-training and cross-domain baselines, achieving better performance with fewer samples. Project page: https://hongzhiruan.github.io/AutoScale/.

## Pre / Mid / Post-Training Breakdown
- **Pre/Mid-training Data Engine**: Dynamically adjusts synthetic vs. real scene mixtures based on closed-loop policy performance rather than naively dumping all synthetic clips into training.

## Engineering Takeaways & Limitations
- High-impact production lesson: naive synthetic data scaling causes distribution shift and wastes training FLOPs; closed-loop guided mixing unlocks genuine scaling.

## Graph Links
- Connected nodes: [[long-tail-data-scarcity]], [[real-synthetic-data-mixing]], [[shadow-mode-data-engine]], [[sim-to-real-visual-gap]]
