---
id: failure_mode/sim-to-real-visual-gap
type: failure_mode
title: "Sim-to-Real Visual & Policy-Perception Gap"
stage: [pre-training, post-training]
severity: high
tags: [sim-to-real, simulation, closed-loop, domain-shift]
summary: "Synthetic simulators and neural renderers exhibit visual/observational shifts that corrupt policy perception and mask true closed-loop driving failures."
edges:
  related_to: [failure_mode/open-loop-closed-loop-gap]
---

## Overview
Even photorealistic closed-loop simulators can introduce subtle appearance, geometry, or reactive-agent mismatches that distort policy perception or cause naive real-synthetic co-training mixtures to shift away from real-world deployment distributions.

## Graph Links
- Related to [[open-loop-closed-loop-gap]]
