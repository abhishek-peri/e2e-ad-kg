---
id: failure_mode/mode-collapse
type: failure_mode
title: "Multi-Modal Trajectory Mode Collapse"
stage: [mid-training]
severity: high
tags: [multimodal, planning, averaging-artifact]
summary: "Unimodal L1/L2 regression averages conflicting valid maneuvers (e.g., pass left vs. pass right), producing unsafe straight-into-obstacle trajectories."
edges: {}
---

## Overview
Real driving is inherently multi-modal (yield vs. merge, left vs. right bypass, lane-change vs. stay). Single-trajectory regression under L1/L2 loss converges to the conditional mean—which frequently lies in an invalid or colliding corridor.

## Graph Links
- Mitigated by [[anchor-vocabulary-trajectory-head]], [[truncated-diffusion-planning]], [[diffusiondrive]], [[hydra-mdp]]
