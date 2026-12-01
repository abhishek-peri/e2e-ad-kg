---
id: technique/truncated-diffusion-planning
type: technique
title: "Anchor-Conditioned Truncated Diffusion / Flow Matching Planning"
stage: [mid-training, post-training]
paradigm: [diffusion-policy]
tags: [diffusion, flow-matching, truncated-denoising, multimodal]
summary: "Starts diffusion denoising from Gaussian-perturbed multi-mode trajectory anchors instead of pure noise, enabling multi-modal planning in 2 denoising steps."
edges:
  addresses_failure_mode: [failure_mode/mode-collapse, failure_mode/inference-latency-bottleneck]
---

## Overview
Standard diffusion policies require 20–50 denoising steps from pure Gaussian noise, breaking real-time driving latency budgets. Truncated diffusion initializes from clustered prior trajectory anchors with small noise variance, capturing rich multi-modality in ~2 inference steps.

## Graph Links
- Used in [[diffusiondrive]]
- Related engineering pattern: [[anchor-vocabulary-trajectory-head]]
