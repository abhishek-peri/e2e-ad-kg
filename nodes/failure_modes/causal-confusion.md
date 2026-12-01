---
id: failure_mode/causal-confusion
type: failure_mode
title: "Causal Confusion & Covariate Shift in Imitation Learning"
stage: [mid-training, post-training]
severity: critical
tags: [imitation-learning, compounding-error, distribution-shift]
summary: "Pure behavioral cloning latches onto spurious correlations (e.g., past ego motion) and drifts into unseen recovery states during closed-loop rollouts."
edges: {}
---

## Overview
Supervised imitation learning trains only on expert state distributions. When the policy drifts slightly off-lane or encounters an unusual interactive yield, it lacks recovery demonstrations—compounding errors into off-road departures or collisions.

## Graph Links
- Mitigated by [[closed-loop-rl-post-training]], [[rad]], [[shadow-mode-data-engine]]
