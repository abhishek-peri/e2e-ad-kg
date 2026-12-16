---
id: paper/universe-vam
type: paper
title: "UNIVERSE: Unified Video Action Models for Autonomous Driving with Flexible Mask-Modulated Modality Generation"
date: "2026-07-06"
venue: "NeurIPS 2026"
arxiv_id: "2607.05133"
url: "https://arxiv.org/abs/2607.05133"
code_url: "https://github.com/xiaomi-mlab/UNIVERSE"
stage: [pre-training, mid-training, post-training]
paradigm: [world-model, diffusion-policy]
read_status: skimmed
tags: [neurips-2026, world-action-model, dit, visibility-mask, fast-inference]
summary: "A unified Video-Action Diffusion Transformer (DiT) using a Modality-Decoupling Visibility Mask so video pre-training supervises shared action parameters while inference skips costly video generation."
edges:
  builds_on: [paper/gaia-1, paper/diffusiondrive]
  uses_technique: [technique/flow-matching-e2e-driving, technique/world-model-pretraining, technique/latent-world-action-reasoning]
  addresses_failure_mode: [failure_mode/inference-latency-bottleneck, failure_mode/long-tail-data-scarcity]
  authored_by_org: [org/xiaomi-mlab]
---

## Core Idea
World Action Models (WAMs) can improve action generalization in autonomous driving by learning scene dynamics through dense future-video supervision. However, deploying such models often requires costly future-video generation, while architectures that bypass video rollout typically separate video and action parameters or alter their learned dependencies at inference. We introduce UNIVERSE, a unified video-action model built on a single mask-modulated Diffusion Transformer (DiT) that combines shared-parameter learning with modality-independent inference. Its Modality-Decoupling Visibility Mask allows future video and trajectory tokens to attend to a common historical context while blocking mutual attention between the two future modalities. As a result, future-video supervision directly updates the parameters used for trajectory denoising, yet video tokens can be omitted at test time without changing the trajectory branch's training-time attention dependencies. The same model supports trajectory-only, video-only, and joint video-action generation. Trajectory-only inference achieves a 4.3x speedup over coupled video-action rollout with comparable planning accuracy. UNIVERSE achieves 91.0 PDMS on NAVSIM, compared with 89.6 for a Two-DiT variant, and demonstrates strong zero-shot transfer to nuScenes and Bench2Drive without target-domain fine-tuning. Controlled ablations further support the complementary benefits of shared parameters, dense video co-training, and modality-decoupled visibility.

## Pre / Mid / Post-Training Breakdown
- **Pre/Mid-training**: Jointly trains future video tokens and trajectory tokens inside a single shared-parameter DiT with dense future-video supervision.
- **Post-training / Inference**: Modality-Decoupling Visibility Mask enables action-only inference without running expensive future-video rollouts or altering learned weights.

## Engineering Takeaways & Limitations
- Solves a classic WAM deployment dilemma: get dense video world-model supervision during training while keeping on-car inference fast and action-only.

## Graph Links
- Connected nodes: [[diffusiondrive]], [[gaia-1]], [[inference-latency-bottleneck]], [[latent-world-action-reasoning]], [[long-tail-data-scarcity]], [[world-model-pretraining]], [[xiaomi-mlab]]
