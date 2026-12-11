---
id: paper/autovla-d
type: paper
title: "AutoVLA-D: Learn a Trajectory-Geometric Condition from Reasoning for Autonomous Driving VLA"
date: "2026-11-09"
venue: "NeurIPS 2026"
arxiv_id: "2611.12382"
url: "https://arxiv.org/abs/2611.12382"
stage: [mid-training]
paradigm: [vla]
read_status: skimmed
tags: [neurips-2026, vla, action-tokenization, differential-trajectory, autoregressive]
summary: "Introduces TrajCond—a discrete 1D-Brohan differential action trajectory token generated before continuous numeric waypoints—to bridge action-oriented reasoning and continuous trajectory prediction."
edges:
  uses_technique: [technique/vla-cot-adaptation]
  addresses_failure_mode: [failure_mode/reasoning-planning-disconnect]
---

## Core Idea
Autoregressive VLA planning usually predicts continuous trajectories as the final output, but driving instructions often describe actions rather than ego states, which weakens direct conditioning on the final continuous trajectory. We address this gap with TrajCond, which introduces a discrete trajectory-geometric condition for VLA planning. Specifically, we represent TrajCond as a 1D-Brohan differential action trajectory and learn it with a two-stage training framework before final continuous trajectory prediction. With the simultaneous autoregressive generation of discrete and numeric trajectories, we name our method AutoVLA-D (Double). Experiments on NAVSIM navtest, nuScenes, and NeuroNCAP show that discrete trajectories are weaker as direct outputs but more effective as TrajCond, consistently improving final continuous trajectory prediction across closed-loop and open-loop driving benchmarks. Code is available at https://github.com/ShivaTeam/AutoVLA-D.

## Pre / Mid / Post-Training Breakdown
- **Mid-training (Two-stage)**: First learns discrete differential trajectory-geometric tokens (`TrajCond`) from reasoning, then jointly generates discrete and continuous numeric trajectories in one autoregressive pass.

## Engineering Takeaways & Limitations
- Discrete local differential tokens act as an effective geometric bridge between high-level driving language and continuous `(x, y)` coordinates.

## Graph Links
- Connected nodes: [[reasoning-planning-disconnect]], [[vla-cot-adaptation]]
