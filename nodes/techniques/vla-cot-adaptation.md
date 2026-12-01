---
id: technique/vla-cot-adaptation
type: technique
title: "VLM/VLA Driving Adaptation with CoT Reasoning & Waypoint Tokenization"
stage: [mid-training]
paradigm: [vla]
tags: [vlm, vla, chain-of-thought, tokenization, world-knowledge]
summary: "Adapts pre-trained Vision-Language Models to emit scene explanations, meta-actions, and tokenized future waypoints from raw camera inputs."
edges:
  addresses_failure_mode: [failure_mode/long-tail-data-scarcity]
---

## Overview
Bridges web-scale VLM semantic understanding (construction signage, gestures, rare objects) into driving control via mid-training SFT on driving Q&A, chain-of-thought scene reasoning, and continuous/discrete trajectory tokens.

## Graph Links
- Used in [[emma]]
- Latency trade-off mitigated by [[dual-system-async-inference]]
