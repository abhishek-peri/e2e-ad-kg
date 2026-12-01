---
id: benchmark/navsim
type: benchmark
title: "NAVSIM (Non-Reactive Closed-Loop Simulation Benchmark)"
date: "2024-06-21"
url: "https://github.com/autonomousvision/navsim"
eval_mode: pseudo-closed-loop
metrics: [PDMS, NC, DAC, TTC, Comfort, EP]
tags: [navsim, pdms, simulation-score]
summary: "Data-driven pseudo-closed-loop benchmark built on OpenScene/nuPlan scoring multi-metric safety and progress via PDMS."
edges:
  addresses_failure_mode: [failure_mode/open-loop-closed-loop-gap]
---

## Overview
Evaluates E2E planners on challenging non-trivial driving scenarios using **Predictive Driver Model Score (PDMS)** combining No-Collision (NC), Drivable Area Compliance (DAC), Time-to-Collision (TTC), Comfort, and Ego Progress (EP). Much stronger signal than nuScenes L2, though background agents are non-reactive in v1.
