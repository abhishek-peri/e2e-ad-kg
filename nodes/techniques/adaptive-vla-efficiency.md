---
id: technique/adaptive-vla-efficiency
type: technique
title: "Adaptive Reasoning, Dynamic Routing & Token Compression for Fast VLAs"
stage: [mid-training, post-training]
paradigm: [vla, dual-system]
tags: [efficient-vla, token-compression, layer-routing, adaptive-cot, single-pass]
summary: "Reduces VLA inference latency via aggressive vision token compression, dynamic layer routing, route-aware CoT triggering, and single-pass coarse-to-refine decoding."
edges:
  builds_on: [technique/vla-cot-adaptation, technique/dual-system-async-inference]
  addresses_failure_mode: [failure_mode/inference-latency-bottleneck, failure_mode/reasoning-planning-disconnect]
---

## Overview
Addresses the severe onboard compute and latency bottleneck of full-scale driving VLAs by modulating depth/reasoning per scene complexity, compressing high-res images into compact visual tokens, and eliminating multi-pass text decoding overhead on routine driving.

## Graph Links
- Builds on [[vla-cot-adaptation]], [[dual-system-async-inference]]
