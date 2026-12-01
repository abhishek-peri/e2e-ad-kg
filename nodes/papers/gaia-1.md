---
id: paper/gaia-1
type: paper
title: "GAIA-1: A Generative World Model for Autonomous Driving"
date: "2023-09-29"
venue: "Wayve Tech Report / arXiv 2023"
arxiv_id: "2309.17080"
url: "https://arxiv.org/abs/2309.17080"
stage: [pre-training]
paradigm: [world-model]
read_status: reference
tags: [world-model, video-diffusion, autoregressive, foundation-model]
summary: "9B-parameter generative driving world model predicting realistic future driving video conditioned on past frames, text prompts, and ego actions."
edges:
  uses_technique: [technique/world-model-pretraining]
  addresses_failure_mode: [failure_mode/long-tail-data-scarcity]
  authored_by_org: [org/wayve]
---

## Core Idea
Formulates driving world modeling as next-token prediction over interleaved image, text, and action tokens (World Model Transformer), followed by a video diffusion decoder that renders temporally coherent high-resolution video rollouts.

## Pre / Mid / Post-Training Breakdown
- **Pre-training**: Self-supervised next-token prediction over ~4,700 hours of UK driving video (~420M frames), encoding images with a DINO-regularized VQ-VAE so tokens capture semantics rather than raw pixel textures.
- **Decoder**: Video diffusion model trained to reconstruct smooth, physically plausible frames from discrete world-model tokens.

## Engineering Takeaways & Limitations
- Semantic image tokenization (DINO distillation into VQ-VAE) is critical so autoregressive world models predict high-level traffic dynamics instead of wasting capacity on low-level textures.
- High compute cost for multi-camera real-time closed-loop simulation; primarily used for pre-training, scenario synthesis, and offline evaluation.

## Graph Links
- Technique: [[world-model-pretraining]]
- Companion engineering blog: [[wayve-gaia-world-models]]
- Organization: [[wayve]]
