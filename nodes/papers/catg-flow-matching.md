---
id: paper/catg-flow-matching
type: paper
title: "Beyond Imitation: Constraint-Aware Trajectory Generation with Flow Matching For End-to-End Autonomous Driving"
date: "2025-10-30"
venue: "arXiv"
arxiv_id: "2510.26292"
url: "https://arxiv.org/abs/2510.26292"
authors:
  - Lin Liu
  - Guanyi Yu
  - Ziying Song
  - Junqiao Li
  - Caiyan Jia
  - Feiyang Jia
  - Peiliang Wu
  - Yandan Luo
stage: [mid-training, post-training]
paradigm: [diffusion-policy]
read_status: deep-read
tags: [arxiv, flow-matching, constrained-generation, energy-matching, reward-conditioned, navsim]
summary: "Introduces Constrained Flow Matching (CATG) with velocity-field correction, compliant-anchor flow initialization, Energy Matching ESDF training, and Ego-Progress reward conditioning, earning 2nd place and the Innovation Award (51.31 EPDMS) in the ICCV NAVSIM v2 Challenge."
edges:
  uses_technique: [technique/flow-matching-e2e-driving]
  implements_practice: [practice/anchor-vocabulary-trajectory-head]
  addresses_failure_mode: [failure_mode/mode-collapse]
  evaluated_on:
    - target: benchmark/navsim
      metrics: { EPDMS_Challenge: 51.31 }
---

## Core Idea
Imitation-learning planners suffer from mode collapse due to single ground-truth supervision, whereas pure generative planners suffer from high sampling variance and lack explicit mechanisms to enforce hard safety and road-geometry constraints such as Driving Area Compliance (DAC). **CATG** (Constraint-Aware Trajectory Generation) replaces behavior cloning with rectified flow matching ($X_t = t X_1 + (1-t) X_0$) conditioned via classifier-free guidance on flexible control signals—an 8,192-anchor FPS vocabulary, target point, driving command, and offline simulator-computed Ego Progress (EP) reward—and injects hard feasibility constraints directly into the generative process via three mechanisms:
1. **Constraining the Velocity Field (CVF)**: Computes an ideal reference velocity $v_t^c = X_1^C - X_0$ toward a DAC-compliant vocabulary anchor $X_1^C$ and corrects the predicted flow velocity via $v_t' = v_t + \frac{2\lambda (v_t \cdot v_t^c)}{\|v_t^c\|^2} v_t^c$ ($\lambda = -0.1$).
2. **Constraining Intermediate Variables (CIV)**: Eliminates drift from random Gaussian initialization by originating the flow directly at a DAC-compliant anchor $X_1^C \in \text{vocab}_{\text{anchor}}$ and letting the flow model refine it into a plausible trajectory.
3. **Constraint-Aware Training (CAT)**: Adopts a two-stage Energy Matching framework that encodes DAC via a Euclidean Signed Distance Field (ESDF) energy function so trajectories are pushed away from road boundaries toward high-energy feasible regions.

## Pre / Mid / Post-Training Breakdown
- **Scene Encoding**: Follows a TransFuser perception backbone producing agent queries $Q_{ag}$, ego query $Q_{eg}$, BEV features $F_B$, and binary road segmentation $M_{0,1}$ fused with BEV positional encoding $Pos_B$. Noisy trajectory states $X_t$ are encoded by a U-Net encoder and cross-attended sequentially with $Q_{ag}$, $(F_B, M_{0,1}, Pos_B)$, and $Q_{eg}$.
- **Mid-Training (Stage 1 — 90 Epochs)**: Jointly trains rectified flow matching, perception, and map segmentation on `NavTrain` (batch size 64, lr $2\times 10^{-4}$), matching GT trajectories to closest anchors via DTW distance and conditioning on offline simulator EP scores.
- **Post-Training (Stage 2 — 10 Epochs & Test-Time Guidance)**: Fine-tunes the flow model under the Energy Matching objective with ESDF road-compliance penalties (batch size 64, lr $2\times 10^{-4}$). At inference, sets EP=1 for assertive progress, samples 100 candidates over 100 steps from top-100 GTRS anchors, and ranks candidates plus vocabulary anchors using a pre-trained GTRS (V2-99) scorer.

## Key Results
- **ICCV NAVSIM v2 End-to-End Driving Challenge**: Achieved **51.31 EPDMS**, securing **2nd place** overall and the **Innovation Award**.
- Qualitative comparisons demonstrate that anchoring flow initialization on a DAC-compliant trajectory (CIV) avoids off-road excursions observed in unconstrained Gaussian-noise sampling.

## Engineering Takeaways & Limitations
- Establishes the core constrained rectified-flow + Energy Matching blueprint that the same author group subsequently expanded and benchmarked extensively in [[guideflow]] (CVPR 2026).
- **Limitations**: Running 100 ODE sampling steps for 100 candidate trajectories is computationally expensive, and naive step reduction degrades trajectory quality. Relies on an external pre-trained GTRS (V2-99) scorer at inference.

## Graph Links
- Uses technique: [[flow-matching-e2e-driving]]
- Implements practice: [[anchor-vocabulary-trajectory-head]]
- Addresses failure mode: [[mode-collapse]]
- Evaluated on: [[navsim]]
