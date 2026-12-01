---
id: benchmark/bench2drive
type: benchmark
title: "Bench2Drive (Multi-Ability Closed-Loop CARLA Benchmark)"
date: "2024-06-06"
url: "https://github.com/Thinklab-SJTU/Bench2Drive"
eval_mode: closed-loop-sim
metrics: [DrivingScore, SuccessRate, Efficiency, Comfortness]
tags: [closed-loop, carla, multi-ability]
summary: "Closed-loop CARLA v2 benchmark evaluating 44 interactive driving scenarios across 220 routes with standardized expert training data."
edges:
  authored_by_org: [org/opendrivelab]
  addresses_failure_mode: [failure_mode/open-loop-closed-loop-gap]
---

## Overview
Provides a standardized closed-loop evaluation protocol in CARLA v2 covering merging, overtaking, emergency braking, give-way, and traffic signs, separating true interactive closed-loop control from open-loop memorization.
