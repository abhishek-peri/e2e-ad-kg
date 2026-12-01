---
id: technique/dual-system-async-inference
type: technique
title: "Dual-System Fast/Slow Architecture & Distillation"
stage: [post-training]
paradigm: [dual-system, vla]
tags: [system-1-system-2, async, distillation, real-time]
summary: "Pairs a low-frequency VLM reasoning backbone (1–2 Hz System 2) with a high-frequency real-time trajectory planner (10–20 Hz System 1), or distills offline teachers into edge policies."
edges:
  builds_on: [technique/vla-cot-adaptation]
  addresses_failure_mode: [failure_mode/inference-latency-bottleneck]
---

## Overview
Decouples semantic long-tail reasoning from low-latency closed-loop control. System 2 handles complex scenes (construction detours, gestures) and guides System 1 via latent tokens, meta-commands, or reference trajectories—or acts purely as an offline teacher/auto-labeler during training.

## Graph Links
- Addresses [[inference-latency-bottleneck]]
- Discussed in [[waymo-foundation-model-safety]]
