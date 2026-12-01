---
id: practice/closed-loop-eval-harness
type: practice
title: "Closed-Loop & Reactive Simulation Evaluation Over Open-Loop L2"
stage: [post-training, cross-cutting]
eng_area: [eval-harness, simulation]
tags: [evaluation, regression-testing, closed-loop, ci-cd]
summary: "Never gate E2E driving model promotions on open-loop L2 error alone; require multi-metric closed-loop/reactive simulation (NC, DAC, TTC, Comfort, EP) and perturbation tests."
edges:
  addresses_failure_mode: [failure_mode/open-loop-closed-loop-gap]
---

## Problem & Production Context
Open-loop L2 displacement error can improve while real-world closed-loop collision rate degrades (via ego-status shortcut overfitting or sluggish braking).

## Engineering Pattern
1. Maintain a tiered eval pyramid: fast pseudo-closed-loop (`[[navsim]]` PDMS) per training run -> reactive closed-loop sim (`[[bench2drive]]`, neural 3DGS replay) per candidate release -> shadow mode + closed-course/fleet validation.
2. Track decomposed safety vs. comfort vs. progress metrics separately so reward hacks (e.g., stopping forever for 0% collisions) are immediately visible.
3. Include **ego-status dropout / perturbation probes** to verify the planner actually relies on visual perception.

## Graph Links
- Motivated by [[ad-mlp-ego-status]]
- Documented in [[waymo-foundation-model-safety]]
