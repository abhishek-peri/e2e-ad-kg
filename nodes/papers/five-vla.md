---
id: paper/five-vla
type: paper
title: "FIVE-VLA: Fast and EffectIVE Autonomous Driving with Recurrent Action Memory"
date: "2026-09-16"
venue: "NeurIPS 2026"
arxiv_id: "2609.18623"
url: "https://arxiv.org/abs/2609.18623"
stage: [mid-training, post-training]
paradigm: [vla]
read_status: skimmed
tags: [neurips-2026, fast-vla, token-compression, recurrent-memory, single-pass]
summary: "Compresses 448x896 driving images into just 98 visual tokens (>5x reduction), bypasses text generation for single-pass trajectory prediction, and adds Recurrent Action Memory (RAM)."
edges:
  uses_technique: [technique/adaptive-vla-efficiency, technique/vla-cot-adaptation]
  addresses_failure_mode: [failure_mode/inference-latency-bottleneck]
---

## Core Idea
State-of-the-art vision-language-action models (VLA) for autonomous driving face critical limitations: excessive parameter counts, inefficient high-resolution image processing, and lack of temporal memory. We introduce Fast and EffectIVE VLA (FIVE-VLA) to address these through two key contributions. First, we employ an efficient vision encoder that processes high-resolution ($448 \times 896$) images while generating only 98 tokens, over $5\times$ fewer than existing approaches, and bypass text generation entirely for single-pass trajectory prediction. Second, we propose Recurrent Action Memory (RAM), a lightweight module that conditions action prediction on previous action tokens, providing temporal context critical for manoeuvres such as overtaking and emergency braking. With only 641M parameters, FIVE-VLA completes $\sim$10 percentage points more routes without traffic rule infractions than the previous state-of-the-art VLA on the challenging Bench2Drive closed-loop driving benchmark. Non-reactive open-loop simulation on the large-scale real-world NVIDIA Physical AI AV dataset shows 10.2% and 7.7% lower collision-violation rates than SimLingo in single- and four-view settings, respectively. Additionally, FIVE-VLA runs at $\sim$30 fps on an A100 and $\sim$4 fps on a T4 GPU (proxy to an edge device), representing an 8-30$\times$ speedup over previous methods. Project page: https://www.five.ai/research/five-vla

## Pre / Mid / Post-Training Breakdown
- **Mid-training Architecture**: Aggressive visual token compression (98 tokens at high resolution) + lightweight Recurrent Action Memory (RAM) for temporal consistency.
- **Inference Optimization**: Bypasses slow autoregressive text decoding for direct single-pass control.

## Engineering Takeaways & Limitations
- Shows how combining extreme visual token reduction with lightweight temporal action memory makes VLA policies practical for real-time edge inference.

## Graph Links
- Connected nodes: [[adaptive-vla-efficiency]], [[inference-latency-bottleneck]], [[vla-cot-adaptation]]
