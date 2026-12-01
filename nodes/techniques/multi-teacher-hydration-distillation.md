---
id: technique/multi-teacher-hydration-distillation
type: technique
title: "Multi-Teacher Simulation & Human Knowledge Distillation (Hydra)"
stage: [mid-training, post-training]
paradigm: [imitation-learning, modular-e2e]
tags: [distillation, rule-based-teacher, trajectory-scoring, vocabulary]
summary: "Trains a multi-head trajectory scorer against both human imitation and offline rule-based simulation metrics (collision, drivable area, comfort, TTC)."
edges:
  addresses_failure_mode: [failure_mode/mode-collapse, failure_mode/open-loop-closed-loop-gap]
---

## Overview
Instead of regressing one human trajectory, scores a large clustered trajectory vocabulary across multiple specialized teacher heads—combining human likelihood with closed-loop simulator safety/comfort metrics computed offline.

## Graph Links
- Used in [[hydra-mdp]]
- Related engineering pattern: [[anchor-vocabulary-trajectory-head]]
