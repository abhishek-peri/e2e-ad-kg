---
id: failure_mode/long-tail-data-scarcity
type: failure_mode
title: "Long-Tail Rare Event Scarcity"
stage: [pre-training, mid-training]
severity: critical
tags: [long-tail, data-engine, synthetic-data]
summary: "Safety-critical corner cases (construction zones, police hand gestures, wrong-way vehicles) are vanishingly rare in raw fleet logs."
edges: {}
---

## Overview
99%+ of real-world driving miles are mundane lane-keeping. Scaling raw uncurated driving hours hits diminishing returns unless paired with targeted hard-example mining, world-model synthetic generation, or VLM world knowledge transfer.

## Graph Links
- Mitigated by [[shadow-mode-data-engine]], [[world-model-pretraining]], [[vla-cot-adaptation]], [[nvidia-cosmos-physical-ai]]
