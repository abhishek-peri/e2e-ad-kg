---
id: failure_mode/inference-latency-bottleneck
type: failure_mode
title: "On-Vehicle Inference Latency Bottleneck"
stage: [post-training]
severity: high
tags: [latency, real-time, edge-deployment, vla, diffusion]
summary: "Large VLM/VLA backbones and multi-step diffusion heads exceed real-time 10–20 Hz on-car control budgets without truncation or async distillation."
edges: {}
---

## Overview
Autoregressive VLAs (2–5 Hz) and standard 20–50 step DDIM diffusion planners struggle to meet strict <50–100 ms closed-loop control budgets on automotive SoCs (e.g., Orin/Thor). Requires truncated denoising, anchor conditioning, quantization, or dual-system async architectures.

## Graph Links
- Addressed by [[diffusiondrive]], [[truncated-diffusion-planning]], [[dual-system-async-inference]]
