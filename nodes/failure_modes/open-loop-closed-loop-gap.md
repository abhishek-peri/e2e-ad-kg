---
id: failure_mode/open-loop-closed-loop-gap
type: failure_mode
title: "Open-Loop L2 vs. Closed-Loop Driving Divergence"
stage: [cross-cutting]
severity: critical
tags: [evaluation, ego-status, shortcut-learning]
summary: "Models achieving strong open-loop L2 displacement error often fail catastrophically in closed-loop driving due to ego-status extrapolation shortcuts."
edges: {}
---

## Overview
In open-loop benchmarks (`[[nuscenes]]`), ego velocity/acceleration alone predicts >75% of future straight-line trajectories. Planners overfit to ego-status kinematic extrapolation and ignore perception cues—causing severe collisions once deployed closed-loop where small errors compound.

## Graph Links
- Exposed by [[ad-mlp-ego-status]]
- Mitigated by [[closed-loop-eval-harness]], [[navsim]], [[bench2drive]]
