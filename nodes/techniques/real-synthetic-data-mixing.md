---
id: technique/real-synthetic-data-mixing
type: technique
title: "Closed-Loop Real-Synthetic Data Mixing & Curriculum Scaling"
stage: [pre-training, mid-training]
paradigm: [imitation-learning, world-model]
tags: [data-mixture, synthetic-data, co-training, curriculum-learning]
summary: "Dynamically optimizes scene-type and quantity ratios between real driving logs and synthetic simulator/world-model data under fixed training budgets."
edges:
  addresses_failure_mode: [failure_mode/long-tail-data-scarcity, failure_mode/sim-to-real-visual-gap]
  implements_practice: [practice/shadow-mode-data-engine]
---

## Overview
Replaces naive concatenation of synthetic driving clips with closed-loop feedback-guided data mixing that balances real-world fidelity against targeted synthetic coverage of rare failure scenarios.

## Graph Links
- Implements [[shadow-mode-data-engine]]
