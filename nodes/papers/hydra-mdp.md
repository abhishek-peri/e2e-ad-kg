---
id: paper/hydra-mdp
type: paper
title: "Hydra-MDP: End-to-end Multimodal Planning with Multi-target Hydra-Distillation"
date: "2024-06-10"
venue: "CVPR 2024 E2E Driving Challenge Winner"
arxiv_id: "2406.06978"
url: "https://arxiv.org/abs/2406.06978"
code_url: "https://github.com/NVlabs/Hydra-MDP"
stage: [mid-training, post-training]
paradigm: [modular-e2e, imitation-learning]
read_status: deep-read
tags: [cvpr-2024, distillation, trajectory-vocabulary, navsim, rule-teacher]
summary: "Scores a clustered trajectory vocabulary using multi-teacher distillation combining human imitation with offline rule-based closed-loop simulator metrics."
edges:
  builds_on: [paper/uniad]
  uses_technique: [technique/multi-teacher-hydration-distillation]
  implements_practice: [practice/anchor-vocabulary-trajectory-head]
  addresses_failure_mode: [failure_mode/mode-collapse, failure_mode/open-loop-closed-loop-gap]
  evaluated_on:
    - target: benchmark/navsim
      metrics: { PDMS_ResNet34: 86.5, PDMS_ensemble: 91.3 }
  authored_by_org: [org/nvidia]
---

## Core Idea
Moves away from single-trajectory imitation by evaluating a fixed vocabulary of K-means clustered trajectories (e.g., 8,192 trajectories) with a multi-head Transformer decoder. Each head predicts a distinct simulation metric (No-Collision, Drivable Area, TTC, Comfort, Progress) distilled from an offline rule-based simulator alongside human imitation likelihood.

## Pre / Mid / Post-Training Breakdown
- **Pre-training**: Image + LiDAR BEV perception encoder.
- **Mid-training**: Multi-target knowledge distillation from both human demonstrations and rule-based simulator teacher labels across the full trajectory vocabulary.
- **Post-training**: Weighted test-time trajectory selection combining predicted safety, progress, comfort, and imitation scores.

## Engineering Takeaways & Limitations
- Cleanly bridges neural E2E perception with explicit closed-loop safety objectives without unstable online RL training.
- Relies on a fixed discrete trajectory vocabulary (smoothness and coverage depend on K-means cluster density; later relaxed by continuous refinement in `[[diffusiondrive]]`).

## Graph Links
- Technique: [[multi-teacher-hydration-distillation]]
- Practice: [[anchor-vocabulary-trajectory-head]]
- Evaluated on [[navsim]]
- Organization: [[nvidia]]
