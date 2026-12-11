---
id: paper/orbis-2
type: paper
title: "Orbis 2: A Hierarchical World Model for Driving"
date: "2026-07-17"
venue: "NeurIPS 2026"
arxiv_id: "2607.15898"
url: "https://arxiv.org/abs/2607.15898"
stage: [pre-training]
paradigm: [world-model]
read_status: skimmed
tags: [neurips-2026, hierarchical-world-model, long-horizon, pre-training]
summary: "Factorizes driving world modeling into a two-level hierarchy: a high-level coarse structural predictor over long horizons guiding a detailed low-level visual generator."
edges:
  builds_on: [paper/gaia-1]
  uses_technique: [technique/world-model-pretraining, technique/latent-world-action-reasoning]
  addresses_failure_mode: [failure_mode/long-tail-data-scarcity]
---

## Core Idea
Current world models operate at a single level of abstraction, with most prioritizing perceptual fidelity while lacking the spatial reasoning and semantic understanding required for real-world downstream tasks. We present a hierarchical driving world model that factorizes future prediction across two levels operating at distinct temporal and abstraction scales: a high-level predictor that forecasts coarse scene structure over extended temporal horizons, and a low-level generator that produces detailed predictions conditioned on the high-level output. This decomposition yields high perceptual fidelity while also capturing strong spatial and semantic representations. We further show that pretraining with a diffusion forcing objective yields substantially richer internal representations than the standard teacher forcing objective, while teacher forcing -- predicting only the next frame from clean context -- produces more stable autoregressive rollouts. We therefore introduce a generic two-stage training paradigm that pretrains the model with diffusion forcing and fine-tunes with teacher forcing, combining the representational benefits of the former with the rollout stability of the latter. Our approach achieves state-of-the-art results across the standard suite of driving world model evaluations on established benchmarks, including long-horizon generation fidelity, steering responsiveness evaluated on counterfactual scenarios, and internal representation quality. Project page with code, demo, checkpoints and qualitative results: https://lmb-freiburg.github.io/orbis2.github.io/

## Pre / Mid / Post-Training Breakdown
- **Pre-training**: Decouples long-horizon coarse semantic/spatial structure prediction from fine-grained pixel rendering across distinct temporal scales.

## Engineering Takeaways & Limitations
- Single-scale video world models trade off spatial reasoning against pixel fidelity; hierarchical factorization preserves both over longer rollouts.

## Graph Links
- Connected nodes: [[gaia-1]], [[latent-world-action-reasoning]], [[long-tail-data-scarcity]], [[world-model-pretraining]]
