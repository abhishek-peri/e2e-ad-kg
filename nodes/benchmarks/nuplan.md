---
id: benchmark/nuplan
type: benchmark
title: "nuPlan & interPlan (Closed-Loop Motion Planning Benchmark)"
date: "2021-06-22"
url: "https://www.nuscenes.org/nuplan"
eval_mode: closed-loop-sim
metrics: [CLS-NR, CLS-R, OLS, interPlan-Score]
tags: [nuplan, interplan, closed-loop, motion-planning]
summary: "Large-scale 1,200+ hour real-world driving dataset and closed-loop simulator (non-reactive CLS-NR and reactive CLS-R), extended by interPlan for interactive stress-test scenarios."
edges:
  addresses_failure_mode: [failure_mode/open-loop-closed-loop-gap, failure_mode/causal-confusion]
---

## Overview
nuPlan is the standard large-scale closed-loop planning benchmark built on over 1,200 hours of real-world urban driving across four cities (Boston, Pittsburgh, Las Vegas, Singapore). It evaluates planners under open-loop (OLS), closed-loop non-reactive (CLS-NR), and closed-loop IDM-reactive (CLS-R) simulation, while **interPlan** augments nuPlan with dense, out-of-distribution interactive maneuvers (nudging around parked vehicles, lane changes in heavy traffic, and unprotected turns).
